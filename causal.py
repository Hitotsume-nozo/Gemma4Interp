import numpy as np
from loader import *
from residual_hook import *
from transformers import AutoModelForMultimodalLM, AutoProcessor
import math
from Logitz import *


def tokenize_prompt(inst, prompt):
    return inst.tokenizer(
        inst.tokenizer.bos_token + prompt,
        return_tensors="pt",
        add_special_tokens=False,
    ).to(inst.model.device)


def get_u_diff(inst, t_clean, t_corrupt):
    W_U = inst.model.get_output_embeddings().weight
    return W_U[t_clean].detach().cpu().float() - W_U[t_corrupt].detach().cpu().float()


def prepare_contrast_pair(inst, clean_prompt, corrupt_prompt, clean_ans, corrupt_ans):
    clean_inputs = tokenize_prompt(inst, clean_prompt)
    corrupt_inputs = tokenize_prompt(inst, corrupt_prompt)

    clean_ids = clean_inputs["input_ids"][0].tolist()
    corrupt_ids = corrupt_inputs["input_ids"][0].tolist()

    assert len(clean_ids) == len(corrupt_ids), (
        f"Length mismatch: clean={len(clean_ids)} vs corrupt={len(corrupt_ids)}"
    )

    diff_positions = [
        i for i, (a, b) in enumerate(zip(clean_ids, corrupt_ids)) if a != b
    ]
    assert len(diff_positions) == 1, (
        f"Expected exactly 1 differing token position, found {diff_positions}"
    )

    t_clean = get_token_id(inst.tokenizer, clean_ans)
    t_corrupt = get_token_id(inst.tokenizer, corrupt_ans)

    return {
        "clean_prompt": clean_prompt,
        "corrupt_prompt": corrupt_prompt,
        "clean_ans": clean_ans,
        "corrupt_ans": corrupt_ans,
        "clean_inputs": clean_inputs,
        "corrupt_inputs": corrupt_inputs,
        "p_subj": diff_positions[0],
        "seq_len": len(clean_ids),
        "t_clean": t_clean,
        "t_corrupt": t_corrupt,
        "u_diff": get_u_diff(inst, t_clean, t_corrupt),
    }


def filter_valid_pairs(inst, candidate_specs):
    valid = []
    for clean_p, corrupt_p, clean_a, corrupt_a in candidate_specs:
        try:
            pair = prepare_contrast_pair(inst, clean_p, corrupt_p, clean_a, corrupt_a)
            valid.append(pair)
        except AssertionError as e:
            print(f"[SKIP] ({clean_a!r} vs {corrupt_a!r}): {e}")
    return valid


@torch.no_grad()
def run_baseline_with_cache(inst, inputs, u_diff, pred_pos=-1):
    holder = {}

    def capture_norm(module, inp, output):
        tensor = output[0] if isinstance(output, tuple) else output
        holder["x_hat"] = tensor[0, pred_pos].detach().cpu().float()

    norm_handle = inst.lm.norm.register_forward_hook(capture_norm)
    try:
        with FwdHook(inst) as hook:
            inst.model(**inputs)
            cache = hook.cache
    finally:
        norm_handle.remove()

    raw_diff = torch.dot(u_diff, holder["x_hat"]).item()
    return raw_diff, cache


def _make_replace_hook(patch_pos, src_vec):
    def hook_fn(module, inp, output):
        tensor = output[0] if isinstance(output, tuple) else output
        patched = tensor.clone()
        patched[:, patch_pos, :] = src_vec.to(
            device=patched.device, dtype=patched.dtype
        )
        if isinstance(output, tuple):
            return (patched,) + output[1:]
        return patched

    return hook_fn


@torch.no_grad()
def run_single_patch(
    inst,
    base_inputs,
    layer_idx,
    patch_pos,
    src_vec,
    u_diff,
    pred_pos=-1,
    extra_hooks=None,
):
    holder = {}
    handles = []

    def capture_norm(module, inp, output):
        tensor = output[0] if isinstance(output, tuple) else output
        holder["x_hat"] = tensor[0, pred_pos].detach().cpu().float()

    handles.append(
        inst.lm.layers[layer_idx].register_forward_hook(
            _make_replace_hook(patch_pos, src_vec)
        )
    )
    if extra_hooks:
        for mod, fn in extra_hooks:
            handles.append(mod.register_forward_hook(fn))
    handles.append(inst.lm.norm.register_forward_hook(capture_norm))

    try:
        inst.model(**base_inputs)
    finally:
        for h in handles:
            h.remove()

    return torch.dot(u_diff, holder["x_hat"]).item()


def sweep_denoising(
    inst,
    pair,
    clean_cache,
    delta_clean,
    delta_corrupt,
    patch_pos,
    also_patch_downstream_ple=False,
    kv_boundary=15,
):
    n_layers = len(inst.lm.layers)
    denom = delta_clean - delta_corrupt
    assert abs(denom) > 1e-6, f"Degenerate baseline gap: {denom}"

    deltas = np.zeros(n_layers, dtype=np.float64)
    recoveries = np.zeros(n_layers, dtype=np.float64)

    for l in range(n_layers):
        src_vec = clean_cache["res_id"][l][:, patch_pos, :]
        extra_hooks = None
        if also_patch_downstream_ple and l < kv_boundary - 1:
            extra_hooks = [
                (
                    inst.lm.layers[k].post_per_layer_input_norm,
                    _make_replace_hook(
                        patch_pos, clean_cache["post_ple"][k][:, patch_pos, :]
                    ),
                )
                for k in range(l + 1, kv_boundary)
            ]

        delta_p = run_single_patch(
            inst=inst,
            base_inputs=pair["corrupt_inputs"],
            layer_idx=l,
            patch_pos=patch_pos,
            src_vec=src_vec,
            u_diff=pair["u_diff"],
            extra_hooks=extra_hooks,
        )
        deltas[l] = delta_p
        recoveries[l] = (delta_p - delta_corrupt) / denom

    return {"deltas": deltas, "recovery": recoveries}


def run_noising_check(
    inst, pair, corrupt_cache, delta_clean, delta_corrupt, patch_pos, layer_indices
):
    denom = delta_clean - delta_corrupt
    results = {}
    for l in layer_indices:
        src_vec = corrupt_cache["res_id"][l][:, patch_pos, :]
        delta_noised = run_single_patch(
            inst=inst,
            base_inputs=pair["clean_inputs"],
            layer_idx=l,
            patch_pos=patch_pos,
            src_vec=src_vec,
            u_diff=pair["u_diff"],
        )
        # 1.0 = full break (dropped clean -> corrupt), 0.0 = no disruption
        disruption = (delta_clean - delta_noised) / denom
        results[int(l)] = {
            "delta_noised": delta_noised,
            "disruption": disruption,
        }
    return results


def run_phase3_for_pair(inst, pair, top_k_noise=5, run_ple_control=True):
    # Pass 1: Clean baseline + cache
    delta_clean, clean_cache = run_baseline_with_cache(
        inst, pair["clean_inputs"], pair["u_diff"]
    )
    # Pass 2: Corrupt baseline + cache
    delta_corrupt, corrupt_cache = run_baseline_with_cache(
        inst, pair["corrupt_inputs"], pair["u_diff"]
    )

    print(
        f"Pair: {pair['clean_ans']!r} vs {pair['corrupt_ans']!r} | "
        f"p_subj={pair['p_subj']} (len={pair['seq_len']}) | "
        f"delta_clean={delta_clean:+.3f}, delta_corrupt={delta_corrupt:+.3f}"
    )

    # Pass 3A: Denoising sweep at subject token (p = p_subj)
    curve_subj = sweep_denoising(
        inst, pair, clean_cache, delta_clean, delta_corrupt, patch_pos=pair["p_subj"]
    )

    # Pass 3B: Denoising sweep at final token (p = -1)
    curve_final = sweep_denoising(
        inst, pair, clean_cache, delta_clean, delta_corrupt, patch_pos=-1
    )

    # Bonus: Subject token + downstream PLE (l+1..14) control
    curve_subj_ple = None
    if run_ple_control:
        curve_subj_ple = sweep_denoising(
            inst,
            pair,
            clean_cache,
            delta_clean,
            delta_corrupt,
            patch_pos=pair["p_subj"],
            also_patch_downstream_ple=True,
        )

    # Bidirectional noising check on top-k peak layers for each curve
    top_subj_layers = np.argsort(curve_subj["recovery"])[::-1][:top_k_noise].tolist()
    top_final_layers = np.argsort(curve_final["recovery"])[::-1][:top_k_noise].tolist()

    noise_subj = run_noising_check(
        inst,
        pair,
        corrupt_cache,
        delta_clean,
        delta_corrupt,
        patch_pos=pair["p_subj"],
        layer_indices=top_subj_layers,
    )
    noise_final = run_noising_check(
        inst,
        pair,
        corrupt_cache,
        delta_clean,
        delta_corrupt,
        patch_pos=-1,
        layer_indices=top_final_layers,
    )

    return {
        "pair": pair,
        "delta_clean": delta_clean,
        "delta_corrupt": delta_corrupt,
        "curve_subj": curve_subj,
        "curve_final": curve_final,
        "curve_subj_ple": curve_subj_ple,
        "noise_subj": noise_subj,
        "noise_final": noise_final,
    }


def print_pair_report(res):
    rec_s = res["curve_subj"]["recovery"]
    rec_f = res["curve_final"]["recovery"]
    print("\n--- Summary Metrics ---")
    print(
        f"p_subj mean recovery L0..14  : {rec_s[:15].mean():+.4f} (L14={rec_s[14]:+.4f})"
    )
    print(
        f"p_subj mean recovery L15..34 : {rec_s[15:].mean():+.4f} (L15={rec_s[15]:+.4f})"
    )
    print(
        f"pos=-1 mean recovery L0..14  : {rec_f[:15].mean():+.4f} (L14={rec_f[14]:+.4f})"
    )
    print(
        f"pos=-1 mean recovery L15..34 : {rec_f[15:].mean():+.4f} (L15={rec_f[15]:+.4f})"
    )

    if res["curve_subj_ple"] is not None:
        rec_sp = res["curve_subj_ple"]["recovery"]
        print(
            f"p_subj+PLE mean L0..14       : {rec_sp[:15].mean():+.4f} "
            f"(L2 plain={rec_s[2]:+.4f} vs +PLE={rec_sp[2]:+.4f})"
        )

    print("\nBidirectional Noising Check (p_subj top layers):")
    for l, d in res["noise_subj"].items():
        print(
            f"  L{l:02d} | denoise_rec={rec_s[l]:+.3f} | "
            f"noise_disrupt={d['disruption']:+.3f} (delta={d['delta_noised']:+.3f})"
        )

    print("\nBidirectional Noising Check (pos=-1 top layers):")
    for l, d in res["noise_final"].items():
        print(
            f"  L{l:02d} | denoise_rec={rec_f[l]:+.3f} | "
            f"noise_disrupt={d['disruption']:+.3f} (delta={d['delta_noised']:+.3f})"
        )


def plot_phase3_single(res, save_path="phase3_patching_single.png"):
    rec_s = res["curve_subj"]["recovery"]
    rec_f = res["curve_final"]["recovery"]
    layers = np.arange(len(rec_s))

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 8), gridspec_kw={"height_ratios": [2.2, 1]}
    )

    ax1.plot(layers, rec_s, marker="o", linewidth=2, label="Curve A: p = p_subj")
    ax1.plot(layers, rec_f, marker="s", linewidth=2, label="Curve B: p = -1")
    if res["curve_subj_ple"] is not None:
        ax1.plot(
            layers[:15],
            res["curve_subj_ple"]["recovery"][:15],
            marker="^",
            linestyle="--",
            linewidth=1.6,
            label="Bonus: p_subj + downstream PLE (l+1..14)",
        )

    ax1.axvline(
        14.5,
        color="crimson",
        linestyle="--",
        linewidth=1.8,
        label="L14 | L15 KV Boundary",
    )
    ax1.axhline(0.0, color="black", linewidth=0.8)
    ax1.axhline(1.0, color="gray", linestyle=":", linewidth=0.9)
    ax1.set_ylabel("Normalized Recovery")
    ax1.set_title(
        f"Causal Activation Patching: {res['pair']['clean_ans'].strip()} -> "
        f"{res['pair']['corrupt_ans'].strip()}"
    )
    ax1.legend()
    ax1.grid(alpha=0.3)

    # Bottom: Bidirectional Sufficiency vs Necessity on peak layers
    entries = []
    for l, d in res["noise_subj"].items():
        entries.append((f"subj L{l}", rec_s[l], d["disruption"]))
    for l, d in res["noise_final"].items():
        entries.append((f"end L{l}", rec_f[l], d["disruption"]))

    x = np.arange(len(entries))
    w = 0.36
    ax2.bar(
        x - w / 2, [e[1] for e in entries], width=w, label="Denoising (Sufficiency)"
    )
    ax2.bar(x + w / 2, [e[2] for e in entries], width=w, label="Noising (Necessity)")
    ax2.set_xticks(x)
    ax2.set_xticklabels([e[0] for e in entries], rotation=20)
    ax2.axhline(0.0, color="black", linewidth=0.8)
    ax2.set_ylabel("Normalized Score")
    ax2.set_title("Bidirectional Check on Top Peak Layers")
    ax2.legend()
    ax2.grid(alpha=0.3, axis="y")

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.show()


def plot_phase3_aggregate(all_results, save_path="phase3_patching_aggregate.png"):
    subj_mat = np.stack([r["curve_subj"]["recovery"] for r in all_results])
    final_mat = np.stack([r["curve_final"]["recovery"] for r in all_results])
    layers = np.arange(subj_mat.shape[1])

    fig, ax = plt.subplots(figsize=(12, 5.5))

    for mat, label, marker in [
        (subj_mat, "Curve A: p = p_subj", "o"),
        (final_mat, "Curve B: p = -1", "s"),
    ]:
        mean = mat.mean(axis=0)
        std = mat.std(axis=0)
        ax.plot(layers, mean, marker=marker, linewidth=2, label=label)
        ax.fill_between(layers, mean - std, mean + std, alpha=0.18)

    if all(r["curve_subj_ple"] is not None for r in all_results):
        ple_mat = np.stack([r["curve_subj_ple"]["recovery"][:15] for r in all_results])
        mean_p = ple_mat.mean(axis=0)
        std_p = ple_mat.std(axis=0)
        ax.plot(
            layers[:15],
            mean_p,
            marker="^",
            linestyle="--",
            linewidth=1.6,
            label="Bonus: p_subj + downstream PLE (l+1..14)",
        )
        ax.fill_between(layers[:15], mean_p - std_p, mean_p + std_p, alpha=0.14)

    ax.axvline(
        14.5,
        color="crimson",
        linestyle="--",
        linewidth=1.8,
        label="L14 | L15 KV Boundary",
    )
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.axhline(1.0, color="gray", linestyle=":", linewidth=0.9)
    ax.set_xlabel("Layer")
    ax.set_ylabel("Normalized Recovery (Mean ± SD)")
    ax.set_title(f"Phase 3 Causal Patching Across {len(all_results)} Matched Pairs")
    ax.legend()
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.show()


CANDIDATE_PAIRS = [
    ("The capital of France is", "The capital of Poland is", " Paris", " Warsaw"),
    ("The capital of Germany is", "The capital of Italy is", " Berlin", " Rome"),
    ("The capital of Spain is", "The capital of Greece is", " Madrid", " Athens"),
    ("The capital of Japan is", "The capital of Egypt is", " Tokyo", " Cairo"),
    ("The capital of Sweden is", "The capital of Norway is", " Stockholm", " Oslo"),
    ("The capital of Austria is", "The capital of Ireland is", " Vienna", " Dublin"),
    ("The capital of Canada is", "The capital of India is", " Ottawa", " Delhi"),
    ("The capital of Portugal is", "The capital of Belgium is", " Lisbon", " Brussels"),
    ("The capital of Turkey is", "The capital of Mexico is", " Ankara", " Mexico"),
    ("The capital of Thailand is", "The capital of Vietnam is", " Bangkok", " Hanoi"),
    (
        "The capital of Finland is",
        "The capital of Denmark is",
        " Helsinki",
        " Copenhagen",
    ),
    (
        "The capital of Hungary is",
        "The capital of Romania is",
        " Budapest",
        " Bucharest",
    ),
    ("The capital of Kenya is", "The capital of Ghana is", " Nairobi", " Accra"),
    ("The capital of Peru is", "The capital of Chile is", " Lima", " Santiago"),
    ("The capital of Argentina is", "The capital of Colombia is", " Buenos", " Bogota"),
]


def run_phase3_main(scale_to_all=False, run_ple_control=True):
    inst = Loader()
    valid_pairs = filter_valid_pairs(inst, CANDIDATE_PAIRS)
    print(
        f"Validated {len(valid_pairs)} / {len(CANDIDATE_PAIRS)} equal-length contrast pairs.\n"
    )

    if not scale_to_all:
        res = run_phase3_for_pair(
            inst, valid_pairs[0], top_k_noise=5, run_ple_control=run_ple_control
        )
        print_pair_report(res)
        plot_phase3_single(res)
        return [res]

    all_results = []
    for pair in valid_pairs:
        res = run_phase3_for_pair(
            inst, pair, top_k_noise=5, run_ple_control=run_ple_control
        )
        if res["delta_clean"] > 0 and res["delta_corrupt"] < 0:
            all_results.append(res)
        else:
            print(
                f"[EXCLUDED FROM AGG] Weak/flipped baseline on {pair['clean_ans']!r} vs {pair['corrupt_ans']!r}"
            )

    plot_phase3_aggregate(all_results)
    return all_results


if __name__ == "__main__":
    run_phase3_main(scale_to_all=True, run_ple_control=True)
