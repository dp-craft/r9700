# Hacker News Submission Card — S4.0

- **Submission type:** Normal link submission (NEVER "Show HN" — Show HN is for runnable tools/demos, not articles).
- **URL:** `https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/`
- **Title (plain, factual, no exclamation marks or editorializing):**
  `Four stages across six runtimes: dense 27B serving on one 32 GB AMD R9700`

## Optional Author Comment (post only if submitting directly)

This documents five months of serving dense 27B coding models (`Qwen3.6-27B` in July, `Qwen3.8-27B` in Sept–Nov) on a single self-purchased AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB) across `llama.cpp`, `hipfire`, host `vLLM`, `vllm-radiance`, `Sly vLLM`, and native `Radiance`.

The biggest practical surprises were not raw peak tok/s: `HIP_FORCE_DEV_KERNARG=0` stopped random bit-44 PCIe BAR `HSA_STATUS_ERROR_MEMORY_FAULT` hangs (`3/3` clean Claude Code sessions on kernel `7.0.0-34`), and turning off lossy Cactus speculative acceptance (`CACTUS_DELTA=0`) dropped raw tok/s from 92.0 to 55.8 yet made blind multi-turn code reviews 2.4× faster in wall time (5,337 → 2,182 s) by eliminating repetition loops.

Main open caveats: `Sly 1.9.1` is measured through `145K` (not yet `145K–262K` or `MAXSEQS=2` at depth), late-November `Sly 1.14.1` and `Radiance 2.3.0` numbers are `n=1` capped-clock smokes, and `MXFP4` vs `IQ4R-L-V4` has a 7.1×–8.3× KL divergence gap (`0.056–0.066` vs `0.0079`) without an end-to-end coding eval yet. All raw campaign rows and launch scripts are in `dp-craft/r9700`.
