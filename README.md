# Gemma4Interp

Mechanistic interpretability experiments on **Gemma 4 E2B Instruct** (`google/gemma-4-E2B-it`) using **Logit Lens**, **Direct Logit Attribution (DLA)**, and **Causal Activation Patching** across all 35 decoder layers.

- **Writeup (GitHub Pages):** Open [index.html](./index.html) locally or via GitHub Pages.

## Key Findings

- **`<bos>` Collapse:** Removing `<bos>` drops the pre-softcap logit difference (`' Paris' - ' London'`) from `+30.75859` to `+6.96891` and shifts top-5 logits negative (`' France'` at `-8.562`, `p = 0.9974`).
- **Layer 3 PLE Gatekeeper:** Plain `p_subj` patching stays squashed across L0–L2 (`~0.11 → ~0.17`) and leaps to `~0.89` at L3, isolating `post_ple[3]` as the dominant token-identity reset switch.
- **L13 → L25 Sliding-Attention Circuit:** ~97% of subject identity for the shared upper layers lives in **L13's sliding KV bank** (not L14's full KV bank), and **L25** (sliding reader, `head_dim = 256`) retrieves it on `pos = -1`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> **Note:** `google/gemma-4-E2B-it` may require Hugging Face authentication (`hf auth login` or `HF_TOKEN`) and GPU memory sufficient for `bfloat16` inference.

## Running

```bash
# 1. Verify model load & inspect decoder layer structure
python3 loader.py

# 2. Run Logit Lens & Direct Logit Attribution (writes dla_logit_lens.png)
python3 Logitz.py

# 3. Run Causal Activation Patching across matched capital pairs
#    (writes phase3_patching_aggregate.png; set scale_to_all=False for single pair)
python3 causal.py
```

## Preview the Writeup Locally

```bash
python3 -m http.server 8000
# Open http://localhost:8000
```

## Repository Structure

| Path                                             | Description                                                                                      |
| :----------------------------------------------- | :----------------------------------------------------------------------------------------------- |
| `loader.py`                                      | Loads `google/gemma-4-E2B-it` with `AutoModelForMultimodalLM` and `AutoProcessor`                |
| `residual_hook.py`                               | `FwdHook` context manager capturing `x0`, `post_attn`, `post_mlp`, `post_ple`, and `res_id`      |
| `Logitz.py`                                      | Logit Lens, pre-softcap DLA (with frozen RMSNorm & `layer_scalar` suffix products), and plotting |
| `causal.py`                                      | Contrast-pair validation, denoising/noising sweeps, downstream PLE control, and plotting         |
| `Plots/`                                         | Generated figures for clean/corrupted `<bos>` and single/aggregate causal patching               |
| `dum_e.md`                                       | Full Markdown writeup draft                                                                      |
| `index.html`, `styles.css`, `app.js`, `audio.js` | Static GitHub Pages monograph (zero build step)                                                  |

## License

MIT — see [LICENSE](./LICENSE).
