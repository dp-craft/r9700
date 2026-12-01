# Hacker News Submission Card — S5.4

- **Submission type:** Normal link submission (NEVER "Show HN" — Show HN is for runnable tools/demos, not articles).
- **URL:** `https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/`
- **Title (plain, factual, no exclamation marks or editorializing):**
  `One vLLM flag took a 35B-A3B MXFP4 MoE from 16.6 to 110.2 tok/s on an AMD R9700`

## Optional Author Comment (post only if submitting directly)

Hardware/stack context: single self-purchased AMD Radeon AI PRO R9700 (RDNA4, gfx1201, 32 GB, 210 W cap), Ubuntu 24.04, ROCm 10.1, Sly vLLM 1.9.1 (vLLM 0.32.0), `amd/Qwen3.5-35B-A3B-MXFP4` with a DFlash drafter (K=7), fp8 KV, 262k window, concurrency 1, mean of 3 cold requests at 10k/50k/100k.

The default `EMULATION` MoE backend was dequantizing all 256 experts to BF16 every step (~173 ms/step); `--moe-backend triton_unfused` cut step time to ~27 ms at 10k (6.6× decode, 4.2× at 100k) while costing 13.7–21.5% prefill speed.

Main caveat: `triton_unfused` runs BF16 activations instead of calibrated MXFP4, and we have not yet run a token-agreement or graded-coding correctness check against `EMULATION` (only a sanity prompt). Raw JSONL rows and launch commands are in the public repo (`dp-craft/r9700`); happy to hear from anyone who has tested MXFP4 MoE backend accuracy or multi-user concurrency on RDNA4.
