import torch
import matplotlib.pyplot as plt
from loader import Loader
from residual_hook import FwdHook
from transformers import AutoModelForMultimodalLM, AutoProcessor


def get_token_id(tokenizer, text):
    ids = tokenizer.encode(text, add_special_tokens=False)
    assert len(ids) == 1, f"{text!r} split into {len(ids)} tokens: {ids}"
    return ids[0]


def show_top_predictions(inst, logits_1d, k=5):
    probs = torch.softmax(logits_1d.float(), dim=-1)
    top_p, top_ids = torch.topk(probs, k)
    for p, tid in zip(top_p.tolist(), top_ids.tolist()):
        tok = inst.tokenizer.decode([tid])
        print(f"id={tid:<7} {tok!r:<14} logit={logits_1d[tid].item():>7.3f}  p={p:.4f}")


@torch.no_grad()
def run_logit_lens(inst, cache, y_pos, y_neg, pos=-1):
    norm = inst.lm.norm
    lm_head = inst.model.get_output_embeddings()
    softcap = getattr(inst.model.config.text_config, "final_logit_softcapping", None)

    rows = []
    for l in range(len(inst.lm.layers)):
        x = cache["res_id"][l][0, pos].to(
            device=norm.weight.device, dtype=norm.weight.dtype
        )
        logits = lm_head(norm(x)).float()
        if softcap:
            logits = softcap * torch.tanh(logits / softcap)

        probs = torch.softmax(logits, dim=-1)
        top_id = int(torch.argmax(probs))
        rows.append(
            {
                "layer": l,
                "top_tok": inst.tokenizer.decode([top_id]),
                "top_p": probs[top_id].item(),
                "p_pos": probs[y_pos].item(),
                "p_neg": probs[y_neg].item(),
                "logits": logits.cpu(),
            }
        )
    return rows


@torch.no_grad()
def run_dla(inst, cache, y_pos, y_neg, pos=-1):
    layers = inst.lm.layers
    n_layers = len(layers)
    norm = inst.lm.norm
    W_U = inst.model.get_output_embeddings().weight

    # 1. Unembedding direction (index only 2 rows, no full-vocab copy)
    u_diff = W_U[y_pos].detach().cpu().float() - W_U[y_neg].detach().cpu().float()

    # 2. Frozen final RMSNorm scale (sigma) and weight (gamma)
    x_final = cache["res_id"][n_layers - 1][0, pos].float()
    eps = getattr(norm, "eps", getattr(norm, "variance_epsilon", 1e-6))
    sigma = torch.sqrt(x_final.pow(2).mean() + eps)
    gamma = norm.weight.detach().cpu().float()

    # Fold (gamma / sigma) into u_diff once
    w_eff = (gamma / sigma) * u_diff

    # 3. Suffix products S[l] = alpha[l] * alpha[l+1] * ... * alpha[L-1]
    alphas = [layer.layer_scalar.detach().cpu().float().item() for layer in layers]
    S = [0.0] * n_layers
    running = 1.0
    for l in reversed(range(n_layers)):
        running *= alphas[l]
        S[l] = running

    # 4. Component DLAs
    dla_x0 = S[0] * torch.dot(w_eff, cache["x0"][0, pos].float()).item()
    dla_attn, dla_mlp, dla_ple = [], [], []

    for l in range(n_layers):
        dla_attn.append(
            S[l] * torch.dot(w_eff, cache["post_attn"][l][0, pos].float()).item()
        )
        dla_mlp.append(
            S[l] * torch.dot(w_eff, cache["post_mlp"][l][0, pos].float()).item()
        )
        dla_ple.append(
            S[l] * torch.dot(w_eff, cache["post_ple"][l][0, pos].float()).item()
        )

    # 5. Golden Sanity Check against true pre-softcap logit difference
    x_hat_true = (
        norm(x_final.to(device=norm.weight.device, dtype=norm.weight.dtype))
        .cpu()
        .float()
    )
    true_diff = torch.dot(u_diff, x_hat_true).item()
    sum_dla = dla_x0 + sum(dla_attn) + sum(dla_mlp) + sum(dla_ple)

    print(f"True pre-softcap diff : {true_diff:+.5f}")
    print(f"Sum of all DLAs       : {sum_dla:+.5f}")
    print(f"Abs error             : {abs(sum_dla - true_diff):.2e}")

    return {
        "x0": dla_x0,
        "attn": dla_attn,
        "mlp": dla_mlp,
        "ple": dla_ple,
        "true_diff": true_diff,
        "sum_dla": sum_dla,
    }


def plot_results(lens_rows, dla_res, pos_str, neg_str, save_path="dla_logit_lens.png"):
    layers = [r["layer"] for r in lens_rows]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # Top: Logit Lens
    ax1.plot(
        layers, [r["p_pos"] for r in lens_rows], marker="o", label=f"P({pos_str!r})"
    )
    ax1.plot(
        layers, [r["p_neg"] for r in lens_rows], marker="x", label=f"P({neg_str!r})"
    )
    ax1.set_ylabel("Probability")
    ax1.set_title("Logit Lens Across Layers")
    ax1.legend()
    ax1.grid(alpha=0.3)

    # Bottom: DLA
    width = 0.27
    ax2.bar([l - width for l in layers], dla_res["attn"], width=width, label="Attn")
    ax2.bar(layers, dla_res["mlp"], width=width, label="MLP")
    ax2.bar([l + width for l in layers], dla_res["ple"], width=width, label="PLE")
    ax2.axhline(0, color="black", linewidth=0.8)
    ax2.set_xlabel("Layer")
    ax2.set_ylabel("Direct Logit Attribution")
    ax2.set_title(f"DLA ({pos_str!r} - {neg_str!r}) | x0 = {dla_res['x0']:+.3f}")
    ax2.legend()
    ax2.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.show()


def main():
    inst = Loader()
    prompt = "The capital of France is"
    pos_str, neg_str = " Paris", " London"

    inputs = inst.processor(text=prompt, return_tensors="pt").to(inst.model.device)
    with FwdHook(inst) as hook:
        with torch.no_grad():
            out = inst.model(**inputs)

    print("Top-5 predictions at pos = -1:")
    show_top_predictions(inst, out.logits[0, -1])

    y_pos = get_token_id(inst.tokenizer, pos_str)
    y_neg = get_token_id(inst.tokenizer, neg_str)

    lens_rows = run_logit_lens(inst, hook.cache, y_pos, y_neg, pos=-1)
    max_lens_err = (
        (lens_rows[-1]["logits"] - out.logits[0, -1].cpu().float()).abs().max().item()
    )
    print(f"\nLogit Lens L34 max abs err vs model logits: {max_lens_err:.2e}\n")

    dla_res = run_dla(inst, hook.cache, y_pos, y_neg, pos=-1)
    plot_results(lens_rows, dla_res, pos_str, neg_str)


if __name__ == "__main__":
    main()
