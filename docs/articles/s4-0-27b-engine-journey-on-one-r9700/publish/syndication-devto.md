---
title: "Four Stages, Six Runtimes, One 32 GB GPU: Dense 27B Serving from July to November 2026"
published: false
description: "Moving a dense 27B coding agent from 27.8 to 80.5 tok/s on one AMD Radeon AI PRO R9700 took Qwen3.6 to 3.8, DFlash2 drafting, HIP_FORCE_DEV_KERNARG=0, and CACTUS_DELTA=0."
tags: localllm, rocm, vllm, amd
canonical_url: https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/
---

*Originally published at [https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/). Raw benchmark campaigns and scripts: [dp-craft/r9700](https://github.com/dp-craft/r9700).*

**Moving a 27B coding agent from 27.8 tok/s at 32K in July to 80.5 tok/s at 145K in October required upgrading Qwen3.6 to Qwen3.8, adding speculative drafting, four runtime transitions across six serving stacks, a PCIe BAR kernel memory-fault fix, and turning off a lossy speculative sampler—not faster hardware.**

*Dajka Péter (dp-craft) · measurements taken July–November 2026*

> **Disclosure:** Self-purchased AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB); no affiliation with AMD, llama.cpp, hipfire, vLLM, Sly, Radiance, or the model publishers. An LLM agent (Claude) drafted the text from the author's committed benchmark reports; measurements, analysis decisions, editing, and conclusions are the author's.

## The Four-Stage Progression

| Stage | Model & Runtime | Config / Depth | Prefill (tok/s) | Decode (tok/s) | Key Outcome |
|---|---|---|---:|---:|---|
| **July 2026** | `Qwen3.6-27B` `Q4_K_M` · `llama.cpp` Vulkan `b9950` | f16 KV, `MTP=0` / `MTP=1` @ 32K (`n=3`) | 756.3 / 716.7 | 27.8 / 55.2 | Same-file MTP doubled 32K decode (`2.0×`, `INFERRED`); warm prefix reuse cut 32K TTFT `13.7×` (`42.66 → 3.12 s`). At `~132.9K`, budgets past `4096` added `+0.3 pts` (`t=0.37`) for `+60 s`. |
| **Sept 2026** | `Qwen3.8-27B` · `hipfire 0.3.0-beta`, host `vLLM 0.29.0`, `vllm-radiance 0.9.3` vs `llama.cpp b10909` | 18K–73K / 8K–98K (`n=3–5`) | 146.7 (`hipfire` @73K) · 222.4 (`vLLM` @32K) | 44.32 (`vllm-radiance` @98K) vs 35.43 (`llama.cpp` @98K) | `hipfire` rejected (73K prefill cliff, zero multi-agent cache, 37% silent GPU hangs); `vllm-radiance` (`auto` KV) proved flat decode scaling to 98K, crossing `llama.cpp` `q8_0` at 40K (`50.56 vs 49.48`). |
| **Oct 2026** | `Qwen3.8-27B` `MXFP4` · `Sly vLLM 1.6.0 → 1.9.1` (`ROCm 10.1`) | `fp8` KV, `DFlash2` (`k=7`), `CACTUS_DELTA=0` @ 10K–145K (`n=2`) | 3,266 → 2,125 | 100.2 → 80.5 | `HIP_FORCE_DEV_KERNARG=0` fixed bit-44 PCIe BAR memory faults (`3/3` clean boots on `1.6.0` / kernel `7.0.0-34`); `CACTUS_DELTA=0` stopped repetition loops (`5,337 → 2,182 s` blind review wall time, `2.4×` faster despite lower raw tok/s). |
| **Nov 2026** | `Sly 1.14.1` (`MXFP4`) & native `Radiance 2.3.0` (`IQ4R-L-V4`) | 12-arm KLD audit + `n=1` capped-clock smoke (`8K` / `~10.5K`) | 3,382 / 3,337 (`Sly`) vs 2,751 / 2,256 (`Radiance`) | 91.1 / 58.8 (`Sly`) vs 52.4 / 72.3 (`Radiance`) | `Sly 1.14.1` saved `2,381 MiB` VRAM (`n=1`); `MXFP4` carries `7.1×–8.3×` higher KL divergence than `IQ4R-L-V4` (`0.056–0.066` vs `0.0079`, `INFERRED`). |

## Practical Recommendation on One R9700

1. **Long-context agentic throughput (`100K–145K` measured inside a `260K–262K` window):** `Sly vLLM 1.9.1` (proven through `145K`; `1.14.1` pending `100K+` `n=2` validation) with `RedHatAI/Qwen3.8-27B-MXFP4`, `fp8` KV, `DFlash2` (`k=7`), `HIP_FORCE_DEV_KERNARG=0`, and `CACTUS_DELTA=0` (container `RADIANCE_CACTUS_DELTA=0`).
2. **Fidelity-critical work:** Native `Radiance 1.17.0` with `IQ4R-L-V4` (`0.0079` KLD vs `0.056–0.066` for `MXFP4`, `--gpu-headroom-mib 596`).
3. **Simple zero-Docker setups (`≤64K` context):** `llama.cpp` Vulkan with `f16` KV and `MTP=1` (avoid `q8_0` KV if prefill speed matters).

Read the full canonical report—with all milestone tables, the three-way `10K` Sly reconciliation (`122.3` vs `100.2` vs `86.9` tok/s), root-cause diagnoses, and exact launch recipes—at **[https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/)**.

---

*© 2026 Dajka Péter (dp-craft). All rights reserved. Links and brief attributed quotes are permitted; reproducing, republishing, or commercial use without prior written permission is prohibited.*
