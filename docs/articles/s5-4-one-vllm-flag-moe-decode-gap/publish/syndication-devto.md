---
title: "One vLLM flag took a 35B-A3B MXFP4 MoE from 16.6 to 110.2 tok/s decode on one AMD R9700 (6.6× at 10k context)"
published: false
description: "On one AMD Radeon AI PRO R9700 (32 GB), vLLM's default EMULATION MoE backend expands all 256 experts to BF16 on every step. Setting --moe-backend triton_unfused lifted decode from 16.6 to 110.2 tok/s at 10k (6.6×) and 15.8 to 67.3 tok/s at 100k (4.2×), at a 13.7–21.5% prefill cost."
tags: vllm, rocm, amd, localllm
canonical_url: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/
cover_image: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/img/F1-feed-1080x1080.png
---

*Originally published at [https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/). Raw benchmark rows and scripts: [dp-craft/r9700](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly).*

**On this setup vLLM's default MoE backend for an MXFP4 checkpoint expands every expert to BF16 on every step, and that was the limit. The speed result is measured with a speculative-decoding drafter, one request at a time; whether the faster backend's output is correct is not yet checked.**

*Dajka Péter (dp-craft) · measurements taken 2026-11-04*

**Stack:** AMD Radeon AI PRO R9700 (RDNA4, gfx1201, 32 GB; 32,624 MiB reported), board power cap 210 W, PCIe 8 GT/s x16, CPU governor `powersave` · Ubuntu 24.04, kernel 7.0.0-38-generic, ROCm 10.1 · image `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (`sha256:9744caf31e96…`, vLLM 0.32.0) · `amd/Qwen3.5-35B-A3B-MXFP4@2e19c657` + drafter `z-lab/Qwen3.5-35B-A3B-DFlash@52cb554b` (7 draft tokens, lossless acceptance) · `--max-model-len 262000`, `--gpu-memory-utilization 0.93`, fp8 KV cache, concurrency 1, cold prompts, 256 generated tokens, mean of 3 requests per depth.

> **Disclosure:** Self-purchased AMD Radeon AI PRO R9700; no affiliation with AMD, vLLM, the Sly image, or the model publishers. An LLM agent (Claude) drafted the text from the author's benchmark reports and committed result rows; measurements, analysis decisions, editing, and conclusions are the author's.

## Key Result

Under vLLM's default `EMULATION` MoE backend, `amd/Qwen3.5-35B-A3B-MXFP4` decoded at **16.6, 15.4, and 15.8 tok/s** at 10k, 50k, and 100k tokens of context (`MEASURED`, mean of 3). That backend expands all 256 experts of every layer from 4-bit to BF16 on every forward pass (~96 GB of memory traffic per step, `INFERRED`).

Adding one flag, `--moe-backend triton_unfused`, lifted decode to **110.2, 92.9, and 67.3 tok/s** — **6.6× at 10k, 6.0× at 50k, and 4.2× at 100k** (`INFERRED` ratios of unrounded measured means) — while freeing KV pool capacity (`305,666 → 448,702` tokens).

The trade-off: prefill slowed **13.8%, 21.5%, and 13.7%** across the three depths (`INFERRED`), so cold-prompt replies shorter than ~7 tokens at 10k, ~53 at 50k, or ~88 at 100k lose on total request time (`INFERRED`).

![Decode rose 6.6× at 10k, 6.0× at 50k, and 4.2× at 100k with --moe-backend triton_unfused while prefill slowed 13.7–21.5%](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/img/F1-2x.png)

| Context depth | Decode `EMULATION` (tok/s) | Decode `triton_unfused` (tok/s) | Decode ratio (`INFERRED`) | Prefill `EMULATION` → `triton_unfused` (tok/s) | Step time (`INFERRED`) |
|---|---:|---:|---:|---|---|
| 10k (10,157–10,159) | 16.6 | **110.2** | 6.6× | 5,739 → 4,946 (−13.8%) | ~173 → ~27 ms |
| 50k (49,324–49,327) | 15.4 | **92.9** | 6.0× | 4,740 → 3,721 (−21.5%) | ~187 → ~32 ms |
| 100k (97,950–97,953) | 15.8 | **67.3** | 4.2× | 3,679 → 3,175 (−13.7%) | ~182 → ~44 ms |

*All decode/prefill means are `MEASURED` (mean of 3 requests, DFlash drafter, concurrency 1). Ratios and percentage changes are `INFERRED` from unrounded means.*

## What to Check Before Enabling It

1. **Check your startup log:** `Using 'EMULATION' Mxfp4 MoE backend` confirms you are hitting the per-step dequantization path.
2. **Verify output correctness first:** `triton_unfused` runs BF16 activations instead of the checkpoint's calibrated MXFP4. Only a sanity prompt ran here; run greedy token-agreement or graded tasks against `EMULATION` before production use.
3. **Mind short cold-prompt replies:** If cold prompts at 100k generate fewer than ~88 tokens, the slower prefill (`+4.22 s` TTFT at 100k) outweighs the decode speedup.
4. **Need ~200 tok/s on one R9700?** Best measured here on Qwen3.5-35B-A3B was 110.2 tok/s at 10k; a same-day run of `keptn/ornith-1.5-35b-a3b-w4a8` on native Radiance 1.16.0 (MTP 3) reached **219.8, 205.0, and 174.5 tok/s** (`INFERRED` client-clock rates, coding quality untested; raise `--gpu-headroom-mib` above its 96 MiB default if sharing a desktop).

For all 5 figures, break-even curves, per-request Appendix A rows, and exact launch commands (Appendix B), read the full canonical report at **[https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/)**.

---

*© 2026 Dajka Péter (dp-craft). All rights reserved. Links and brief attributed quotes are permitted; reproducing, republishing, or commercial use without prior written permission is prohibited.*
