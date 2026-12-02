# r/LocalLLaMA Author Fact Sheet — S4.0 (Data Only — Do NOT Paste as Prose)

> **Policy reminder (`r/LocalLLaMA`):** Write your post in your own words and voice; use this file **only** as a verified table and number reference.

## 1. Paste-Ready Hardware & Milestone Table

**Hardware:** Single self-purchased AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB / 32,624 MiB), Ubuntu 24.04 (`kernel 6.17` in July → `7.0.0-34` / `7.0.0-38` in Sept–Nov; `ROCm 7.x` → `10.1`).

| Date | Model | Engine & Config | Depth | Prefill (tok/s) | Decode (tok/s) | Key Note |
|---|---|---|---|---:|---:|---|
| Jul 2026 | `Qwen3.6-27B` `Q4_K_M` | `llama.cpp` Vulkan `b9950` (`f16` KV, `MTP=0 / 1`, `n=3`) | 32K | 756.3 / 716.7 | 27.8 / 55.2 | Same-file MTP `2.0×`; warm prefix TTFT `42.66 → 3.12 s` (`13.7×`) |
| Sep 2026 | `Qwen3.8-27B` `mq4-pro` | `hipfire 0.3.0-beta` (`ROCm 10.0`, `DFlash`, `n=5` med) | 73K | 146.7 (`flash_prefill=1`) | 11.4 (`23.2` AR) | Rejected: prefill cliff >32K, 0 multi-agent cache, 37% hangs |
| Sep 2026 | `Qwen3.8-27B` `INT4` | `vllm-radiance 0.9.3` (`auto` KV, `MTP-3`, `n=3`) | 8K–98K | — | 42.11 → 44.32 | Crossed `llama.cpp b10909` `q8_0` (`67.40 → 35.43`) at 40K |
| Oct 2026 | `Qwen3.8-27B` `MXFP4` | `Sly vLLM 1.9.1` (`fp8` KV, `DFlash2 k=7`, `δ 0`, `n=2`) | 10K–145K | 3,266 → 2,125 | 100.2 → 80.5 | Proven to 145K inside `262K` window (`kernel 7.0.0-38`) |
| Nov 2026 | `Sly 1.14.1` vs `Radiance 2.3.0` | `n=1` capped clocks (`2350/875 MHz`) | 8K / ~10.5K | 3,382/3,337 vs 2,751/2,256 | 91.1/58.8 vs 52.4/72.3 | `Sly 1.14.1` `-2,381 MiB` VRAM; `MXFP4` `7.1×–8.3×` higher KLD than `IQ4R-L-V4` |

## 2. Verified Number Inventory (from `sources.md`)
- **July (`llama.cpp` Vulkan `b9950`, `Qwen3.6-27B`):** `q8_0` KV prefill tax `-11.8%` (32K) / `-19.1%` (64K); at `~132.9K`, `rb4096 → 16384` moved TS% `+0.3 pts` (`t=0.37`, ns) for `+60 s` (`156.9 → 216.7 s`), with `1,551–2,841 MiB` GTT spill across 14 cells.
- **October fixes:**
  - `HIP_FORCE_DEV_KERNARG=0`: stopped bit-44 PCIe BAR `MEMORY_FAULT` (`~12/21` pre-fix → `3/3` clean Claude Code sessions on `Sly 1.6.0` / `kernel 7.0.0-34`).
  - `CACTUS_DELTA=0` (container `RADIANCE_CACTUS_DELTA=0`): `δ 0.5` ran `92.0 tok/s` raw but burned `49%` of output in loops (`0/3` clean briefs, `5,337 s`); `δ 0` ran `55.8 tok/s` and finished in `2,182 s` (`2.4×` faster wall time).
- **Three `10K` Sly decode numbers (do not conflate):** `122.3` (`1.8.1`, `δ 0.5`, `ctx 110K`), `100.2` (`1.9.1`, `δ 0`, `ctx 262K`, `temp 0.2`, `n=2`), `86.9` (`1.9.1`, `δ 0`, `ctx 262K`, `temp 1.0`, `dp-sharp`, `n=3`).
- **KLD audit (`2026-11-09`):** `Q8_0` baseline `0.00176` floor; `IQ4R-L-V4` `0.0079`; six `MXFP4` arms `0.056–0.066` (`7.1×–8.3×` higher KLD than `IQ4R-L-V4`, `INFERRED`).
- **Key caveats:** `27.8 → 80.5` crosses `Qwen3.6 → 3.8` + `AR → DFlash2`; `145K–262K` and `MAXSEQS=2` at depth unmeasured; late-Nov `1.14.1` / `2.3.0` runs are `n=1` capped-clock smokes; `MXFP4` vs `IQ4R-L-V4` coding-eval quality untested.
- **Links:**
  - Canonical article: `https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/`
  - Public repo: `https://github.com/dp-craft/r9700`

## 3. Subreddit Compliance Checklist
- [ ] Prose written by you in your own voice (disclose polish only if used).
- [ ] State self-purchased R9700 / zero vendor affiliation.
- [ ] Keep self-promotion within the 1-in-10 community norm.
