# r/LocalLLaMA Author Fact Sheet — S5.4 (Data Only — Do NOT Paste as Prose)

> **Policy reminder (`r/LocalLLaMA`):** The subreddit bans primarily LLM-generated post copy (permitting only disclosed light polish for non-native English writers who draft the text themselves). Write your post in your own words and voice; use this file **only** as a verified table and number reference.

## 1. Paste-Ready Hardware, Stack & Results Table

**Setup:** Single self-purchased AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB / 32,624 MiB, 210 W cap), Ubuntu 24.04, kernel `7.0.0-38-generic`, ROCm `10.1`, `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (vLLM `0.32.0`), `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` (`K=7`), `--max-model-len 262000`, `--gpu-memory-utilization 0.93`, fp8 KV, concurrency 1, cold prompts, 256 output tokens, mean of 3 requests per depth.

| Depth | `EMULATION` decode (tok/s) | `triton_unfused` decode (tok/s) | Decode ratio (`INFERRED`) | `EMULATION` prefill (tok/s) | `triton_unfused` prefill (tok/s) | Total 256-tok time (s) |
|---|---:|---:|---:|---:|---:|---:|
| 10k | 16.6 | 110.2 | 6.6× | 5,739 | 4,946 (−13.8%) | 17.1 → 4.4 |
| 50k | 15.4 | 92.9 | 6.0× | 4,740 | 3,721 (−21.5%) | 27.1 → 16.1 |
| 100k | 15.8 | 67.3 | 4.2× | 3,679 | 3,175 (−13.7%) | 43.1 → 34.7 |

## 2. Verified Number Inventory (from `sources.md`)
- **Flag:** `--moe-backend triton_unfused` (replaces default `Using 'EMULATION' Mxfp4 MoE backend`).
- **Mechanism (`INFERRED`):** `EMULATION` dequantizes all 256 experts/layer from 4-bit to BF16 every forward pass (~96 GB/step, ~173 ms/step at 10k); `triton_unfused` drops step time to ~27 ms at 10k while tokens/step barely moves (2.88 vs 2.95).
- **Prefill / TTFT cost (`MEASURED` / `INFERRED`):** TTFT rose `1.77 → 2.05 s` (+0.28 s) at 10k, `10.41 → 13.25 s` (+2.85 s) at 50k, `26.63 → 30.85 s` (+4.22 s) at 100k. Break-even on cold prompts: ~7 / ~53 / ~88 output tokens (`INFERRED`).
- **Memory (`MEASURED`):** KV pool grew `305,666 → 448,702` tokens; peak VRAM `31,597` vs `31,327` MiB (≥1,027 MiB free; zero GPU faults).
- **Same-day native Radiance 1.16.0 contrast:** `keptn/ornith-1.5-35b-a3b-w4a8` (MTP 3) hit `219.8 / 205.0 / 174.5` tok/s decode and `13,059 / 8,029 / 5,301` tok/s prefill (`INFERRED` client-clock rates; different model, engine, quant, and drafter; coding quality untested; default 96 MiB headroom left 113 MiB free and crashed Chrome/GNOME Shell).
- **Key caveats to mention:**
  - Output correctness of `triton_unfused` (BF16 activations instead of MXFP4) is **untested** past a sanity prompt.
  - Concurrency 1 with DFlash drafter only; 3 depths (no curve fit past 100k); mean of 3 requests (two cells had wide spread: `110.97 / 91.39 / 76.31` at 50k `triton_unfused`, `19.22 / 14.22 / 14.08` at 100k `EMULATION`).
- **Links:**
  - Canonical article: `https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/`
  - Public repo & raw JSONL: `https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`

## 3. Subreddit Compliance Checklist
- [ ] Prose written by you in your own voice (if you ask an LLM for light grammar polish later, add a 1-line non-native polish disclosure).
- [ ] State self-purchased hardware / no affiliation with AMD, vLLM, or Sly.
- [ ] Keep self-promotion within the subreddit's 1-in-10 participation norm.
- [ ] Attach `img/F1-feed-1080x1080.png` if posting as an image + top comment or text post with inline table.
