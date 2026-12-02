# Hugging Face / GitHub Discussions Note — S4.0

Use only on directly relevant RDNA4 (`gfx1201`) vLLM / Radiance / llama.cpp threads. Lead with pinned versions, exact flags, and caveats.

---

**Subject:** RDNA4 (`gfx1201`, 32 GB) dense 27B long-context serving: `llama.cpp` vs `hipfire` vs `vLLM` / `Sly` / `Radiance` (`CACTUS_DELTA=0` & `HIP_FORCE_DEV_KERNARG=0` findings)

### Key Measured Takeaways (Single AMD Radeon AI PRO R9700, 32 GB)
- **`llama.cpp` Vulkan `b9950` (`Qwen3.6-27B`, July, `n=3`):** Same-file MTP doubled 32K decode (`27.8 → 55.2 tok/s`, prefill `756.3 → 716.7 tok/s`), warm prefix reuse cut 32K TTFT `13.7×` (`42.66 → 3.12 s`), and `q8_0` KV cost `-11.8%` (32K) to `-19.1%` (64K) prefill.
- **`vllm-radiance 0.9.3` (`auto` KV, `MTP-3`) vs `llama.cpp b10909` (`q8_0` KV, `MTP`, `Qwen3.8-27B`, Sept, `n=3`):** Flat decode (`42.11 / 43.43 / 50.56 / 44.32 tok/s` across `8K / 20K / 40K / 98K`, exponent `+0.035`) vs monotonic decay (`67.40 / 57.43 / 49.48 / 35.43 tok/s`, exponent `-0.257`), crossing at 40K.
- **`Sly vLLM 1.6.0 → 1.9.1` (`ROCm 10.1`, `RedHatAI/Qwen3.8-27B-MXFP4`, `fp8` KV, `DFlash2 k=7`, `CACTUS_DELTA=0`, Oct, `n=2`):** `100.2 / 73.9 / 93.9 / 80.5 tok/s` decode and `3,266 / 2,994 / 2,416 / 2,125 tok/s` prefill across `10K / 50K / 100K / 145K` (`ctx 262,000`).
  - `HIP_FORCE_DEV_KERNARG=0` stopped bit-44 PCIe BAR `HSA_STATUS_ERROR_MEMORY_FAULT` hangs (`3/3` clean boots on `Sly 1.6.0` / kernel `7.0.0-34`).
  - `CACTUS_DELTA=0` (container `RADIANCE_CACTUS_DELTA=0`) eliminated `δ 0.5` repetition loops (`49%` loop tokens), cutting blind multi-turn code-review wall time from `5,337 s` to `2,182 s` (`2.4×` faster despite `55.8 vs 92.0` raw tok/s).
- **12-arm KLD audit (`2026-11-09`):** Six `MXFP4` arms clustered at `0.056–0.066` KLD vs `0.0079` for `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad` on native Radiance (`7.1×–8.3×` higher KLD, `INFERRED`).

Full write-up, Appendix B recipes, and raw JSONLs: https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/ (repo: https://github.com/dp-craft/r9700).
