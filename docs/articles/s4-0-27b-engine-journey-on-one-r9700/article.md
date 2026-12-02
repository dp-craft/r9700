<!-- article
id: S4.0
version: 1
updated: 2026-12-02
published: none
skeleton: notes/plans/2026-12-01-27b-engine-journey-draft-outline.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# Four Stages, Six Runtimes, Two Model Generations: Dense 27B Serving on One 32 GB GPU (July–November 2026)

**Moving a 27B coding workflow from July's `Qwen3.6-27B` (27.8 tok/s autoregressive and 55.2 tok/s with same-file MTP at 32K) to October's `Qwen3.8-27B` (80.5 tok/s with `DFlash2` at 145K) required a checkpoint upgrade, speculative drafting, four stages across six runtimes, a kernel memory-fault fix, and disabling a lossy sampler—not tuning alone. `MXFP4` carries `7.1×–8.3×` (`INFERRED`) higher KL divergence against `Q8_0` than `IQ4R-L-V4` (0.056–0.066 vs 0.0079), while `n >= 2` long-context depth curves for `Radiance 2.3.0` (`i8` KV) stay open.**

**Byline:** Dajka Péter (dp-craft) · draft of 2026-12-02 · measurements taken July–November 2026

> **Hardware and software timeline:** One self-purchased AMD Radeon AI PRO R9700 (`gfx1201`, 32,624 MiB VRAM / ~31.86 GiB usable `CLAIMED`), Ryzen 5 3600 CPU, 31 GB RAM (4.7 GiB swap by November; none in July). Ubuntu 24.04 progressed from kernel 6.17 (`ROCm 7.x`, Vulkan `llama.cpp b9950`) in July, through `ROCm 7.13` and `ROCm 10.0` (`HIP 7.15`) in September, to `ROCm 10.1` (`kernel 7.0.0-38-generic`, keeping `7.0.0-34-generic` for the October 23 `Sly 1.6.0` `HIP_FORCE_DEV_KERNARG=0` proof) in October–November. Power was capped at 210 W during September–October sweeps; November `n=1` smoke runs capped clocks at 2350 MHz GFX / 875 MHz memory. **Model split:** July evaluated `Qwen3.6-27B`; September–November evaluated `Qwen3.8-27B`.
>
> **Disclosure:** All hardware was self-purchased by the author. There is no affiliation, sponsorship, or material connection with AMD, `llama.cpp`, `hipfire`, `vLLM`, Sly, Radiance, or the model publishers. All benchmark harnesses, analysis, and articles are independent work by the author; drafts were written with an LLM agent (Claude) from committed benchmark reports in the public repository ([`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700)) and edited and approved by the author (Dajka Péter / dp-craft).

---

## Summary

Between July and November 2026, we moved a dense 27B coding-agent stack across four stages and six runtimes (`llama.cpp`, `hipfire`, host `vLLM`, `vllm-radiance`, `Sly vLLM`, native `Radiance`) on one 32 GB R9700 (`Qwen3.6-27B` in July; `Qwen3.8-27B` from September):

- **July (`llama.cpp` Vulkan `b9950`, `Qwen3.6-27B`, `n=3`):** `MTP` doubled 32K decode (`27.8 → 55.2` tok/s, `716.7` prefill), `q8_0` KV broke our `≤5%` prefill rule (`-11.8%` / `-19.1%` `INFERRED`), and `163,840`-ctx runs spilled `1,551–2,841` MiB to GTT.
- **September (`Qwen3.8-27B`):** `hipfire 0.3.0-beta` stalled past `32,768` tokens (`146.7` vs `594` at `73K`), lacked multi-agent caching, and wedged `7/19` (`37%` `INFERRED`) boots; host `vLLM 0.29.0` (`TRITON_ATTN`) crawled at `222.4` / `14.12` tok/s; `vllm-radiance 0.9.3` (`auto` KV, `n=3`) held flat decode (`42.11 → 44.32`), overtaking `llama.cpp b10909` (`67.40 → 35.43`) at `40K`.
- **October (`Sly vLLM 1.6.0`–`1.9.1`, `ROCm 10.1`):** `HIP_FORCE_DEV_KERNARG=0` fixed bit-44 PCIe BAR memory faults on `1.6.0` (`3/3` clean sessions on `kernel 7.0.0-34-generic`); `1.9.1` (`kernel 7.0.0-38-generic`, `ctx 262,000`, `n=2`) paired `MXFP4`, `fp8` KV, `DFlash2` (`k=7`), and `CACTUS_DELTA=0` to sustain `80.5` decode and `2,125` prefill at `145K` without `δ 0.5` loops.
- **November (KLD & `n=1` smoke):** `MXFP4` showed `0.056–0.066` KLD vs `0.0079` for `IQ4R-L-V4`; `n=1` capped-clock smoke showed `Sly 1.14.1` saving `2,381` MiB (`INFERRED`) VRAM over `1.9.1`, while `Radiance 2.3.0` (`i8` KV forced) lost `13.7%` (`INFERRED`) `10.4K` prefill vs `1.17.0`.

## Key milestone table

*Values in this table and Results are `MEASURED` in the linked committed campaigns unless tagged `INFERRED` or `CLAIMED`.*

| Stage & date | Model / checkpoint | Engine & runtime | KV / ctx / spec | Prefill (tok/s) | Decode (tok/s) | Peak VRAM / outcome | Provenance |
|---|---|---|---|---:|---:|---|---|
| July `2026-07-13` | `Qwen3.6-27B-MTP` (`Q4_K_M`, GGUF) | `llama.cpp` Vulkan `b9950` (`n=3`) | `f16` / `65,536` / `AR` at `32K` | `756.3` | `27.8` | `21,484` MiB (`469` MiB GTT) | [`2026-07-13-0733`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md) |
| July `2026-07-13` | `Qwen3.6-27B-MTP` (`Q4_K_M`, GGUF) | `llama.cpp` Vulkan `b9950` (`n=3`) | `f16` / `65,536` / `MTP-1` at `32K` | `716.7` | `55.2` | `22,949` MiB (`+1,465` MiB `INFERRED` vs AR) | [`2026-07-13-0733`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md) |
| Sept `2026-09-10` | `Qwen3.8-27B` (`mq4-pro`, `16.46` GB) | `hipfire 0.3.0-beta` `ROCm 10.0` (`n=5` med) | `q8_0` / `flash_prefill=1` / `DFlash` at `73K` | `146.7` | `11.4` (`DFlash`; AR `23.2`) | `4.0×` (`INFERRED`) slower than `llama.cpp f16` (`594`); 0 prefix cache | [`2026-09-10-0100`](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md) |
| Sept `2026-09-11` | `RedHatAI/Qwen3.8-27B-INT4` (`W4A16`) | Host `vLLM 0.29.0` (`TRITON_ATTN`) | default / no spec at `32K` | `222.4` | `14.12` | `147.3` s TTFT; `68.7%` attention cost | [`2026-09-11-2047`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-11-2047-vllm-qwen38-27b-int4.md) |
| Sept `2026-09-12` | `Qwen3.8-27B` (`INT4` / `MTP-3`) | `vllm-radiance 0.9.3` (`n=3`) | `auto` (`BF16`) / `114,688` / `MTP-3` at `98K` | `661.8` | `44.32` | Flat decode (`+0.035`), `+25%` (`INFERRED`) vs `b10909` (`35.43`) | [`2026-09-12-1535`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md) |
| Oct `2026-10-22` | `Qwen3.8-27B-Quark-AWQ-MXFP4` | `Sly vLLM 1.6.0` `ROCm 10.1` (`n=2`) | `fp8` / `150,000` / `DFlash2 k=7`, `Cactus 0` at `136K` | `1,499` | `100.5` | `30,442` MiB peak; `2` faults / `84` reqs (`150K AR`, `170K`); `2026-10-23` `HIP_FORCE_DEV_KERNARG=0` fixed (`3/3` on `7.0.0-34`) | [`2026-10-22-1406`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md) |
| Oct `2026-10-30` | `RedHatAI/Qwen3.8-27B-MXFP4` | `Sly vLLM 1.9.1` (`7.0.0-38`, no kernarg flag, `n=2`) | `fp8` / `262,000` / `DFlash2 k=7`, `δ 0` at `145K` | `2,125` | `80.5` | `0` documented faults on `7.0.0-38`; `100.2` decode at `10K` | [`2026-10-30-2232`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth.md) |
| Nov `2026-11-27` (`n=1` smoke) | `RedHatAI` `MXFP4` vs `IQ4R-L-V4` `.rad` | `Sly 1.14.1` vs `Radiance 2.3.0` (capped clocks, `n=1`) | `fp8` vs `i8` / `260,000` / `DFlash2 k=7` at `~10.5K` turn 0 | `3,337` vs `2,256` | `58.8` vs `72.3` | `29,044` vs `31,872` MiB (`-2,828` `INFERRED`); `8K` `3,382`/`91.1` vs `2,751`/`52.4` | [`2026-11-27-1417`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-11-27-1417-sly-radiance-upgrade-27b-inkling.md) |

## Why this journey matters

An interactive coding agent on one 32 GB card holds 32,000 to 150,000 tokens across dozens of tool turns, stressing four coupled limits on 32,624 MiB (~31.86 GiB `CLAIMED`) VRAM: prefill sets whether a cache miss waits 43 s or 9 s; speculative drafting separates ~28 tok/s autoregressive (`AR`) ceilings from 80–100 tok/s; prefix caching avoids re-reading shared prompts from token zero; and 15–19 GB weights plus KV state decide whether context fits on-card or spills over PCIe. Nearly every engine switch shifted which limit broke first.

## Setup

Every run drove the R9700 (`gfx1201`) in exclusive GPU mode, unloading competing servers and checking free VRAM before booting.

**Engine family tree and hybrid geometry:**
- **Standalone:** `llama.cpp` (GGUF, Vulkan/RADV and ROCm/HIP), `hipfire` (`.mq4-pro` + daemon), native `Radiance` (`.rad`, no Python/vLLM).
- **`vLLM`-family:** host `vLLM 0.29.0` (ROCm venv), `vllm-radiance 0.9.3` (`vLLM 0.27.1` + `libr4d`), `Sly vLLM` (`ghcr.io/slybase/vllm-sly-radiance`, adding `MXFP4` `W4A8`, `DFlash2`, Cactus).
- **27B geometry:** `Qwen3.6-27B` and `Qwen3.8-27B` pair 48 `Gated-DeltaNet` linear-attention layers with 16 full-attention layers (64 total; `head_dim` 256, 4 KV / 24 query heads, 6:1 GQA).

Four chronological stages spanned those six runtimes:

1. **July (`llama.cpp` Vulkan `b9950`):** `Qwen3.6-27B-MTP-Q4_K_M` and sibling quants (`UD-Q4_K_XL`, `Q5_K_M`, `Q6_K`, `Qwopus3.6-27B-v1-preview-Q4_K_M`, `Q4_K_S`) with `-ub 2048 -b 4096 -fa on`, `ctx 65,536` (`163,840` at `~132.9K`).
2. **September (`hipfire 0.3.0-beta`, host `vLLM 0.29.0`, `vllm-radiance 0.9.3`, `llama.cpp b10909`):** `Qwen3.8-27B` (`mq4-pro` 16.46 GB, `RedHatAI/Qwen3.8-27B-INT4` `W4A16` `TRITON_ATTN`, `vllm-radiance` `INT4` `MTP-3` `auto` `BF16` KV `ctx 114,688`, `llama.cpp` `UD-Q4_K_XL` `q8_0` KV `ctx 200,000`) at 210 W.
3. **October (`Sly vLLM 1.6.0`–`1.9.1`, `ROCm 10.1`):** `1.6.0` ran `amd/Qwen3.8-27B-Quark-AWQ-MXFP4` (`W4A8`), `fp8` KV, `syvai/Qwen3.8-27B-DFlash2-W4A16` (`k=7`), and `Cactus 0` (`sly-radiance` profile, greedy draft) at `ctx 150,000`/`170,000` with `HIP_FORCE_DEV_KERNARG=0` (`kernel 7.0.0-34-generic`). `1.8.1`/`1.9.1` ran `RedHatAI/Qwen3.8-27B-MXFP4` (`kernel 7.0.0-38-generic`, no kernarg flag) at `ctx 110,000`/`262,000` with `R4D_HYBRID`, `FULL_DECODE_ONLY`, and host `CACTUS_DELTA=0` (mapped to container `RADIANCE_CACTUS_DELTA=0` for bit-exact acceptance; Appendix B lists templates and all env flags).
4. **November (KLD & `n=1` smoke):** 12-arm KLD vs `Q8_0` (`128 × 32`), then capped-clock (`2350/875` MHz) `Sly 1.9.1 → 1.14.1` vs native `Radiance 1.17.0 → 2.3.0` (`StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad`, `260,000/2`, `--gpu-headroom-mib 596`).

## Method

`MEASURED` marks values from committed campaign logs and hardware telemetry; `INFERRED` marks computed ratios, deltas, or curve fits; `CLAIMED` marks hardware specs or external release notes.

Sweeps timed cold unique prompts (`8K–150K`, 256 generated tokens in core sweeps, 512–2,048 in dedicated probes) and `thinking-hard`, separated from warm prefix reuse. Quality and agentic runs tracked coding scores (`64K`, `128K`, `~132.9K`), multi-turn blind code-review / brief-repair wall time, and 12-arm KLD against `Q8_0` (`128 × 32`). Quarantined `ROCM_ATTN` rows (`vLLM 0.29.0`) and voided July `vitest` runs are excluded. Untested: `Sly 1.15.1` on 27B (`start_redhat_27b.sh` switched `2026-11-28`), `Radiance 2.3.0` `n >= 2` depth curves and `i8` KV KLD, and multi-GPU scaling.

---

## Results

### 1. July `llama.cpp` `b9950` doubled 32K decode with MTP (716.7/55.2 vs 756.3/27.8 tok/s), while `q8_0` KV failed prefill

Vulkan `b9950` became our July substrate because ROCm alternatives failed 27B: `vLLM 0.19.1` failed `g32` weights (`ConchLinearKernel`), and `llama.cpp b9950` ROCm/HIP crawled at 8.06–8.23 tok/s (`4K–12K`) before aborting 32K near 25 minutes—leaving Vulkan `~92×` (`INFERRED`: 756.3 at 32K vs 8.23) faster.

On `Qwen3.6-27B-MTP-Q4_K_M` (`ctx 65,536`, `f16` KV, `n=3`; Table A1), `AR` cold prefill fell mildly across `8K / 32K / 64K` (`830.8 / 756.3 / 666.1` tok/s; TTFT `9.79 / 42.66 / 93.63` s) while decode held steady (`29.78 / 27.79 / 25.51` tok/s; `21,484` / `21,536` MiB VRAM):

- **Same-file `MTP` doubled 32K decode (27.8 → 55.2 tok/s, `2.0×` `INFERRED`):** `27.79 → 55.22` tok/s (`n=3`) at `-5.2%` (`INFERRED`) prefill (`756.3 → 716.7` tok/s, `42.66 → 45.02` s TTFT) and `+1,465` MiB (`~1.4` GiB `INFERRED`) VRAM (`21,484 → 22,949` MiB; GTT `469 → 911` MiB).
- **Warm prefix reuse cut 32K TTFT `13.7×` (42.66 → 3.12 s `INFERRED`):** identical follow-ups (`n=4` warm vs `n=3` cold) bypassed re-prefill, matched by `--cache-reuse 256 --cache-ram 8192` (42.70 cold vs 3.11 s warm).
- **`q8_0` KV failed our `≤5%` prefill rule:** prefill fell `-11.8%` (`INFERRED`, 756.3 → 666.9) at 32K and `-19.1%` (`INFERRED`, 666.1 → 539.0) at 64K, saving `-2,061` MiB (`~2.0` GiB `INFERRED`, 19,423 MiB) and `-1,771` MiB (`~1.7` GiB `INFERRED`, 19,765 MiB) at `28.2` / `26.3` tok/s decode.

Quality sweeps set two rules—cap thinking near 2,048–4,096 tokens, and expect safe GTT spill near full VRAM:

- **Shallow tuning (`~50–100` tokens, `n=1`, temp 0.6):** budgets `512–2,048` passed 100% on 11 deterministic tasks (0% runaways) vs 7.1% uncapped `MTP`-on runaways and 0% uncapped `MTP`-off (`Qwopus3.6-27B-v1-preview-Q4_K_M`).
- **Cleanly re-graded 64K / 128K (`n=2`):** `unsloth` `f16` KV scored 68% / 75% / 79% (64K) and 68% / 73% / 73% (128K) at `1,024 / 2,048 / 4,096` budgets; `q8_0` KV at 128K dropped `-2` points (73% → 71%) and collapsed `lru-cache` (78 → 47 on `unsloth`, 66 → 45 on `Qwopus3.6`).
- **Deep stress (`~132.9K`, `ctx 163,840`, `n=15`/cell):** `4,096 → 16,384` bought `+0.3` points (78.3% → 78.6%, `t=0.37`, `sd 1.8`, not significant) for `+59.8 s` (`~60` s, 156.9 → 216.7 s); quants (`Q4_K_M` 78.3%, `UD-Q4_K_XL` 69.8%, `Q5_K_M` 76.5%, `Q6_K` 80.9%) fell within noise (`|t| ≤ 1.98 < 2.776`), and all 14 cells spilled `1,551–2,841` MiB GTT (`Q5_K_M f16` 31,918 MiB VRAM + 2,841 MiB GTT, 0 crashes).

> **FIGURE F1 (spec, not drawn yet):** July `llama.cpp` Vulkan `b9950` (`Qwen3.6-27B`): `8K/32K/64K` `f16` vs `q8_0` KV prefill (`-11.8%` / `-19.1%` `INFERRED`), 32K warm TTFT (`42.66 → 3.12` s, `13.7×` `INFERRED`), and MTP decode vs VRAM (`27.8 → 55.2` tok/s, `+1,465` MiB `INFERRED`).

---

### 2. September brought short-prompt wins, deep cliffs in `hipfire`, Blackwell bottlenecks in host `vLLM`, and flat decode in `vllm-radiance 0.9.3`

We moved to `Qwen3.8-27B` seeking faster deep decode than `llama.cpp b10909` (`UD-Q4_K_XL`, `q8_0` KV, `ctx 200,000`, `MTP`: 67.40 → 35.43 tok/s by 98K) and full OpenAI-compatible serving:

**`hipfire 0.3.0-beta` won short bursts (120.00 tok/s) and failed at depth.** On `ROCm 7.13` (`2026-09-10`, predating `ROCm 10.0`), `hipfire` (`mq4-pro`, 16.46 GB) decoded 512-cap prompts at 120.00 vs 66.32 tok/s on `llama.cpp` (`+81%` `INFERRED`, median of 3; coding 150.30 vs 63.50, 1.55 vs 3.27 s). At depth, `3K/10K` tied (202.0 vs 199.4 s), and across `18K–73K` (`ROCm 10.0`), `llama.cpp + MTP` decoded `55.9 / 63.2 / 54.6 / 41.4` tok/s while `hipfire` 5-layer `DFlash` collapsed to `21.9 / 17.8 / 11.7 / 11.4` (below `AR` 29.5 → 23.2).

- **32,768-token dispatch cliff:** prefill fell `469.0 → 260.5 / 108.7 / 80.5` tok/s across `18K / 37K / 55K / 73K` (exponent `-1.324`, `R² 0.961`, `n=5` med). `developer.flash_prefill=1` plus `developer.flash_prefill_min_ctx=1000000` (avoiding `DFlash` verify collapse to 6.7 tok/s) lifted 73K `1.82×` (`INFERRED`) to 146.7 (exponent `-0.797`, `R² 0.939`, superseding 182.5)—still `1.9×` (`INFERRED`) slower at 18K (901 vs 469) and `4.0×` (`INFERRED`) at 73K (594 vs 146.7) than `llama.cpp f16` (`901 → 594`, exponent `-0.294`, `R² 0.992`).
- **Zero multi-agent cache & silent boot wedges:** alternating 400-char turns between two 70,000-char prompts re-prefilled in 52.4 vs 53.4 s cold (`memory.cask.enabled` cost `-47%` / `1.88×` `INFERRED` prefill on `ROCm 10`), and `37%` (`7/19` `INFERRED`) of draft-free boots froze silently in `gemm_gate_up_mq4g256v2_wmma_gfx12_bt12` while `/health` stayed `ok`.

**Host `vLLM 0.29.0` cured correctness via `TRITON_ATTN`, then hit a Blackwell gate.** Running `RedHatAI/Qwen3.8-27B-INT4` (`W4A16`, no spec) on `TRITON_ATTN` restored clean 32K decode (14.12 tok/s; 16.17 / 1,085.3 at `512/256`), avoiding quarantined `ROCM_ATTN`, yet cut 32K prefill to 222.4 tok/s (147.3 s TTFT, `~292` s total) because `TRITON_ATTN` gated wide prefill tiles to Blackwell (68.7% attention cost).

**`vllm-radiance 0.9.3` proved flat decode across `8K–98K`.** Phase A confirmed `fp8` KV saved zero capacity (138,416-token pool matched `auto`, plus 1.12 GiB draft weights) due to Mamba-attention page alignment. Phase B (`n=3`) therefore pitted `auto` (`BF16`) KV (`ctx 114,688`, `INT4`, `MTP-3`) against `llama.cpp b10909` (`Q4_K_XL`, `q8_0` KV, `ctx 200,000`, `28,101` MiB VRAM + `2,283` MiB GTT). Across `8K / 20K / 40K / 98K`, `vllm-radiance` held flat decode (`42.11 / 43.43 / 50.56 / 44.32`, exponent `+0.035`, `R² 0.208`) while `llama.cpp` slowed (`67.40 / 57.43 / 49.48 / 35.43`, exponent `-0.257`, `R² 0.965`), crossing at **40K** (50.56 vs 49.48 tok/s: `llama.cpp` `+60%` `INFERRED` at 8K, `vllm-radiance` `+25%` `INFERRED` at 98K).

> **FIGURE F2 (spec, not drawn yet):** September `Qwen3.8-27B`: `hipfire 0.3.0-beta` `18K–73K` prefill cliff (`-1.324` vs `-0.797` vs `-0.294` `llama.cpp f16`) paired with `vllm-radiance 0.9.3` (`+0.035`) crossing `llama.cpp b10909` (`-0.257`) at 40K across `8K–98K`.

---

### 3. October `Sly vLLM 1.6.0`–`1.9.1` brought 145K throughput inside a 262K window once `HIP_FORCE_DEV_KERNARG=0` fixed bit-44 faults (`1.6.0`) and `CACTUS_DELTA=0` stopped agentic loops (`1.9.1`)

`Sly vLLM 1.6.0` (`ROCm 10.1`) paired `MXFP4` `W4A8`, `fp8` KV, `R4D_HYBRID`, and `DFlash2` (`k=7`) on `amd/Qwen3.8-27B-Quark-AWQ-MXFP4` (`n=2`, 210 W, `Cactus 0` greedy):

- **Baseline `AR` (`ctx 150,000`, 433,957 pool):** clean `rep 1` prefill reached `2,845 / 2,574 / 2,291 / 1,500` tok/s across `8K / 20K / 40K / 136K` (slower-rep `p50` exponent `-0.206`, `R² 0.845` includes `rep 0` JIT hits; Table A3). Turn 8 at `131K` (`15,084` new on `115,648` cached) cut TTFT to 15.06 vs 90.22 s at `136K` cold; `AR` decode slowed `33.8 → 17.9` tok/s (exponent `-0.227`, `R² 0.924`).
- **With `DFlash2` `k=7` (345,297 pool, `-20%` `INFERRED`, prefix block 64 → 880):** cold decode jumped `4.0×` (`INFERRED`) at 8K (`33.8 → 136.6`) and `5.6×` (`INFERRED`) at 136K (`17.9 → 100.5`); two-rep prefill held `2,645 / 2,640 / 2,356 / 1,499` tok/s (`±3%` of clean `AR`, 30,442 MiB peak). Conv decode hit `108–203` tok/s (`τ = 5.68`, `66.9%` vs `30.6–52.9%` cold—lookup drafting active, causation open), cutting wall time `41%` (`INFERRED`, 184.8 → 108.3 s; 86% in prefill).
- **At `170K` (`MAXLEN 170,000`, `util 0.90`, 332,822 pool):** VRAM peaked at 30,259 MiB (`29.55` GiB) at 148,642 tokens and stayed flat at 29,774 MiB through 169,167 tokens (51.1% pool, GTT 64–120 MiB), decoding 1K thinking at `64.5–66.4` (`~65`) tok/s. Two of three `1.6.0` campaigns faulted (`150K AR` `rep 1` turn 8 at 402 s; `170K DFlash2` `rep 1` turn 7 `~156.4K` at 387.3 s—`2` faults across `84` reqs / `2` of `4` boots; `150K DFlash2` had `0` faults in `29` reqs).

**Solving GPU memory faults (`HIP_FORCE_DEV_KERNARG=0` on `Sly 1.6.0`).** About `12` of `~21` earlier `Sly` boots faulted; pointer logging caught a read at `0x6c94bc6a2000` with bit 44 cleared from `0x7c930da00000` over PCIe BAR. Moving kernargs to host memory via `HIP_FORCE_DEV_KERNARG=0` (`2026-10-23`, `Sly 1.6.0`, `kernel 7.0.0-34-generic`) gave `3/3` clean four-turn `Claude Code` (`claude -p`) sessions plus `1` `llama-swap` boot (`111–150` tok/s decode, `2.4–3.0k` prefill). Open boundary: `1.8.1` and `1.9.1` ran `kernel 7.0.0-38-generic` without that flag (`0` faults `2026-10-24`–`2026-11-17` before defensive restoration on `2026-11-17`).

**Scaling to `262,000` context on `Sly 1.9.1` (`RedHatAI` `MXFP4`, `CACTUS_DELTA=0`, `n=2`, temp 0.2).** `DFlash2` (`k=7`) sustained `100.2 / 73.9 / 93.9 / 80.5` decode and `3,236 / 2,797 / 2,416 / 2,125` prefill (exponent `-0.149`, `R² 0.919`) across `10K / 50K / 100K / 145K`, beating `MTP` (`k=4`: `62.8 / 73.7 / 73.0 / 68.0`) at `27.15 → 22.53` verify steps/s (`36.8 → 44.4` ms/step; step-rate exponent `-0.068` `INFERRED`, `R² 0.895`) vs `51–54` ms/step.

**Reconciling three `10K` `Sly` 27B decode numbers (`RedHatAI` `MXFP4`):**

- **122.3 tok/s:** `Sly 1.8.1`, Cactus `δ 0.5`, `ctx 110,000`, `froggeric-v22.5`, slower of `n=2` (`1.9.1` `δ 0.5` `v22.5-sly2` hit `122.72`).
- **100.2 tok/s:** `Sly 1.9.1`, `CACTUS_DELTA=0`, `ctx 262,000`, `v22.5-sly2`, temp 0.2, `n=2` mean (`91.02` & `109.32`).
- **86.9 tok/s:** `Sly 1.9.1`, `CACTUS_DELTA=0`, `ctx 262,000`, `dp-sharp`, temp 1.0, `n=3` mean (`97.51`, `82.54`, `80.61`; `50K/100K` `96.0/82.5`).

**The Cactus `δ 0.5` loop trap (`+65%` `INFERRED` rate, `2.4×` `INFERRED` wall time).** On `1.8.1`, `δ 0.5` looped `0/3` briefs in 3 h (`9` loops, `777/1,067` or `72.8%` loop windows). On `1.9.1` blind code review (`n=1`, `sharp` template), `δ 0.5` printed `65%` (`INFERRED`) faster (`92.0 vs 55.8` tok/s) yet took `2.4×` (`INFERRED`) longer (`5,337 vs 2,182` s), emitted `4.1×` (`INFERRED`) more tokens (`491,925 vs 120,001`, `49%` `INFERRED` / `239,521` across `7` loops), and scored `16/38 vs 21/38`, while `δ 0.3` aborted (`FAILED`, 514 s). Setting `CACTUS_DELTA=0` became mandatory.

> **FIGURE F3 (spec, not drawn yet):** `Sly 1.9.1` (`δ 0`, `ctx 262,000`) `DFlash2 k=7` vs `MTP k=4` (`10K–145K`), plus the three 10K decode points (`122.3 / 100.2 / 86.9`) and `δ 0.5` vs `δ 0` wall time (`5,337 vs 2,182` s).

---

### 4. Mid-to-late November exposed `MXFP4`'s KLD fidelity gap (0.056–0.066 vs 0.0079) and `n=1` trade-offs between `Sly 1.14.1` and `Radiance 2.3.0`

**Quantization format—not runtime—governed fidelity (`12` arms + `3` re-runs, `128 × 32` vs `Q8_0`):** `UD-Q6_K` (`0.0045`), `IQ4R-L-V4` on `Radiance 1.17.0` `fp8` KV (`0.0079`), `UD-Q4_K_XL` (`0.0164`), six `MXFP4` arms clustered (`0.056–0.066`, `7.1×–8.3×` `INFERRED` above `IQ4R-L-V4` and `3.4×–4.0×` `INFERRED` above `UD-Q4_K_XL`), and `heretic` (`0.089`).

**Late-November `n=1` capped-clock smoke (`2026-11-27`, `2350` MHz GFX / `875` MHz MEM; excluded from headlines):**

- **`Sly 1.9.1 → 1.14.1` (`MXFP4`, `DFlash2 k=7`, `CACTUS_DELTA=0`, `n=1`):** tied `8K` (`3,351 → 3,382` pf, `+0.9%` `INFERRED`; `86.6 → 91.1` dec) and `10.7K` cold turn 0 (`3,262 → 3,337` pf, `+2.3%` `INFERRED`; `60.7 → 58.8` dec), while cutting serving VRAM `-2,381` MiB (`INFERRED`, `31,425 → 29,044` MiB) and removing the boot spike (`32,392` + `3,661` GTT → `28,118` MiB). `Sly 1.15.1` (`2026-11-28` launcher pointer) is untested on 27B; `1.14.1` awaits `100K+` `n=2`.
- **Native `Radiance 1.17.0 → 2.3.0` (`IQ4R-L-V4` `.rad`, `260,000/2`, `--gpu-headroom-mib 596`, `n=1`):** `2.x` drops CLI flags (`--config` YAML) and forces `i8` KV (`fp8` rejected). `8K` tied (`2,739 → 2,751` pf, `+0.4%` `INFERRED`; `49.1 → 52.4` dec), whereas `10,427` cold turn 0 dropped `-13.7%` (`INFERRED`) prefill (`2,614 → 2,256` tok/s; TTFT `3.99 → 4.62` s; decode `81.3 → 72.3`) at `32,188 → 31,872` MiB (`-316` MiB `INFERRED`). Long-context `n >= 2` scaling stays open.
- **Cross-engine `n=1` snapshot:** `Sly 1.14.1` led `Radiance 2.3.0` at `8K` (`+22.9%` `INFERRED` pf `3,382 vs 2,751`; `+73.8%` `INFERRED` dec `91.1 vs 52.4`) and `~10.5K` turn-0 prefill (`+47.9%` `INFERRED`, `3,337 vs 2,256`), **while `Radiance 2.3.0` led decode** (`72.3 vs 58.8`, `-18.7%` `INFERRED` for `Sly`). `Sly 1.14.1` saved `2,828` MiB (`INFERRED`, `29,044 vs 31,872`), while `IQ4R-L-V4` held its `1.17.0` `fp8`-KV fidelity lead (`0.0079` vs `0.056–0.066`; `2.3.0` `i8` KLD pending).

> **FIGURE F4 (spec, not drawn yet):** `Qwen3.8-27B` KLD ladder (`0.0045` to `0.089`) paired with `n=1` capped-clock smoke deltas (`Sly 1.14.1` `-2,381` MiB `INFERRED` VRAM; `Radiance 2.3.0` `-13.7%` `INFERRED` `10.4K` prefill).

---

## Why it happens

Four hardware and kernel boundaries governed this progression on `gfx1201`:

1. **Attention kernels & Blackwell gates:** Vulkan WMMA held `-0.294` prefill decay (`f16` KV), whereas `b9950` ROCm stalled near `~8.1` tok/s, `hipfire` hit a `3.4×` slower fallback past `32,768` tokens, and `TRITON_ATTN` gated wide tiles to Blackwell (`68.7%` attention cost). `Sly` `R4D_HYBRID` and `Radiance` restored wide-tile `gfx1201` prefill.
2. **`W4A8` + `fp8` KV vs `W4A16` / `q8_0`:** `Sly` paired `MXFP4` `W4A8` with `fp8` KV and fused norms (`2,845–3,382` tok/s at `8K–10K`) without `llama.cpp`'s `-11.8%` to `-19.1%` (`INFERRED`) `q8_0` penalty.
3. **Host kernargs & Cactus acceptance:** device kernargs hit a bit-44 read fault (`0x6c94bc6a2000` vs `0x7c930da00000`) over PCIe BAR, fixed by `HIP_FORCE_DEV_KERNARG=0`. Cactus `δ 0.5` boosted single-turn speed (`122.3`) yet caused `49%` (`INFERRED`) loop tokens in multi-turn coding until `CACTUS_DELTA=0` restored exact rejection.
4. **Fidelity tracks quantization:** six `MXFP4` arms hit `0.056–0.066` KLD across `Sly` and `Radiance`, whereas `IQ4R-L-V4` held `0.0079`.

## Where each engine lost or stalled

- **`llama.cpp` Vulkan (`b9950` / `b10909`):** `q8_0` KV lost `-19.1%` (`INFERRED`) 64K prefill and `163,840`-ctx cells spilled `1,551–2,841` MiB GTT (`b9950` ROCm `~8.1` tok/s); `b10909` faded to `35.43` tok/s by `98K` (`2,283` MiB GTT).
- **`hipfire 0.3.0-beta`:** stalled past `32,768` tokens (`146.7` vs `594` at `73K`), missed multi-agent reuse (`52.4` s), dropped `DFlash` decode to `11.4` tok/s, and wedged `37%` (`7/19` `INFERRED`) of draft-free boots.
- **Host `vLLM 0.29.0`:** quarantined on `ROCM_ATTN`; `TRITON_ATTN` crawled at `222.4` prefill / `14.12` decode at `32K`.
- **`Sly vLLM 1.6.0`–`1.15.1`:** `1.6.0` faulted `~12/21` boots pre-`HIP_FORCE_DEV_KERNARG=0`, `1.8.1`/`1.9.1` needed `CACTUS_DELTA=0` vs `72.8%` loop windows, `MXFP4` showed `0.056–0.066` KLD, and `1.15.1` lacks 27B benchmarks.
- **Native `Radiance 2.3.0` (`n=1`):** dropped CLI flags and `fp8` KV (`i8` forced), held `31,872` MiB VRAM (`2,828` MiB `INFERRED` above `Sly 1.14.1`), and lost `13.7%` (`INFERRED`) `10.4K` prefill vs `1.17.0`.

## Limits

- **Model-generation split:** July (`Qwen3.6-27B`) and September–November (`Qwen3.8-27B`) answer within-era questions only; neither `Sly` on `Qwen3.6` nor `133K` coding suites on `Qwen3.8` ran.
- **November `n=1` capped-clock smoke (`2350`/`875` MHz):** flags `-2,381` MiB (`INFERRED`) VRAM savings (`Sly 1.14.1`) and `-13.7%` (`INFERRED`) `10.4K` prefill (`Radiance 2.3.0`) as a smoke gate only ahead of `n >= 2` sweeps.
- **`HIP_FORCE_DEV_KERNARG=0` scope:** proven on `Sly 1.6.0` / `kernel 7.0.0-34-generic` (`3/3`); `1.8.1`/`1.9.1` ran `kernel 7.0.0-38-generic` without it (`0` faults `2026-10-24`–`2026-11-17` before defensive restoration on `2026-11-17`).
- **Open gaps:** `Sly 1.14.1` `100K+` `n >= 2` (`145K–262K` also untested on `1.9.1`), `Sly 1.15.1` 27B coverage, `Radiance 2.3.0` `n >= 2` curves and `i8` KLD, and `Sly 1.6.0` lookup-draft causation (`108–203` tok/s) stay open.

## Scoped recommendation

- **Interactive coding agents (`100K–260K` windows):** pin **`Sly vLLM 1.9.1`** (`ctx 262,000`, `MAXSEQS=1`, proven to `145K` at `80.5` tok/s `n=2`, `145K–262K` unmeasured) or **`Sly vLLM 1.14.1`** (`-2,381` MiB `INFERRED` VRAM smoke at `8K–10.7K` `n=1`, awaiting `100K+` `n=2`), serving `RedHatAI/Qwen3.8-27B-MXFP4`, `syvai/Qwen3.8-27B-DFlash2-W4A16` (`k=7`), `fp8` KV, `CACTUS_DELTA=0`, and `HIP_FORCE_DEV_KERNARG=0`. November's `260,000` / `MAXSEQS=2` window (`2026-11-09`/`2026-11-10` compaction headroom) fits inside the `262K` boot budget; avoid `Sly 1.15.1` until benchmarked.
- **Fidelity-critical 27B (`0.056–0.066` `MXFP4` KLD unacceptable):** pin native **`Radiance 1.17.0`** with `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad` (`0.0079` KLD, `fp8` KV) and `--gpu-headroom-mib 596` (vs `96` default) until `2.3.0` `i8` KLD and `n >= 2` curves land.
- **Zero-Docker or `≤64K` GGUF workflows:** keep **`llama.cpp` Vulkan (`b9950`+)** with **`f16` KV**, `MTP`, and `2,048–4,096` thinking cap (`q8_0` KV fails `≤5%` prefill). Avoid `hipfire 0.3.0-beta` and host `vLLM 0.29.0` for 27B agents.

For MoE `Sly` decode flags and context scaling, see our companion series entries (forthcoming).

## Reproduce

Campaign harnesses, `results.jsonl` logs, and launchers live in [`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700):

- **July `llama.cpp b9950`:** [`2026-07-13-0733-27b-serving-substrate`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-07-13-0733-27b-serving-substrate) · [`2026-07-13-1657-27b-quality-at-depth`](https://github.com/dp-craft/r9700/tree/main/campaigns/quality/2026-07-13-1657-27b-quality-at-depth) · [`2026-07-14-0000-hardest-tasks-27b-vs-35b`](https://github.com/dp-craft/r9700/tree/main/campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b)
- **September (`hipfire`, `vLLM 0.29.0`, `vllm-radiance 0.9.3`):** [`2026-09-10-0100-hipfire-engine-evaluation`](https://github.com/dp-craft/r9700/tree/main/campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation) · [`2026-09-11-2047-vllm-qwen38-27b-int4`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-09-11-2047-vllm-qwen38-27b-int4) · [`2026-09-12-1844-vllm-window-budgets`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-09-12-1844-vllm-window-budgets)
- **October (`Sly 1.6.0`–`1.9.1`, kernarg, Cactus):** [`2026-10-22-1406-vllm-sly-mxfp4-dflash`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash) · [`2026-10-22-1506-vllm-sly-mxfp4-dflash-170k`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-22-1506-vllm-sly-mxfp4-dflash-170k) · [`2026-10-23-0023-vllm-gpu-fault-solved-hip-kernarg`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-23-0023-vllm-gpu-fault-solved-hip-kernarg.md) · [`2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth) · [`2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops`](https://github.com/dp-craft/r9700/blob/main/docs/findings/agentic/2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops.md)
- **November (KLD & `n=1` smoke):** [`2026-11-09-1825-27b-arms-kld`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-09-1825-27b-arms-kld) · [`2026-11-27-1417-sly-radiance-upgrade-27b-inkling`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling)

Core commands (`start_redhat_27b.sh` reads `CLAUDE_CODE_MAX_CONTEXT_TOKENS`, port, and served model name from `settings-redhat.json`; Appendix B holds complete flags):

```bash
# 1. July llama.cpp Vulkan baseline (Qwen3.6-27B)
MODEL=<path-to-Qwen3.6-27B-MTP-Q4_K_M.gguf> BACKEND=vulkan KV=f16 MTP=1 CTX=65536 UB=2048 B=4096 \
  bash stack/serve/llamacpp/serve_llamacpp.sh

# 2a. Standalone Sly vLLM (pin 1.9.1-rocm10.1 or 1.14.1-rocm10.1)
IMAGE=ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1 \
  PROFILE=sly-redhat/redhat-mxfp4-dflash MAXLEN=260000 MAXSEQS=2 CACTUS_DELTA=0 \
  bash stack/serve/vllm/serve_vllm.sh start

# 2b. Workstation launcher (reads host settings-redhat.json, exports CACTUS_DELTA=0 + 27b.conf MAXSEQS=2)
IMAGE=ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1 \
  bash stack/serve/vllm/start_redhat_27b.sh serve
```

## Corrections

- **2026-12-01 (July archive errata):** earlier July posts crossed `unsloth` (70.3) and `Qwopus3.6-27B-v1-preview-Q4_K_M` (31.1) into `2.25×`, rounded MiB-to-GiB slightly (`18,707–18,718` MiB = `18.3` GiB; `20,321–20,652` MiB = `19.8–20.2` GiB), and predated deep-context data; only clean re-graded `64K`/`128K` and `~132.9K` runs appear here.
- **2026-09-10 (`hipfire` prefill correction):** superseded an initial 182.5 tok/s (`2.27×`) 73K claim from one high run with the 5-run median 146.7 tok/s (`1.82×` `INFERRED`), and marked `ROCm 7.13` verdicts superseded by `ROCm 10.0`.
- **Quarantined rows excluded:** broken host `vLLM 0.29.0` `ROCM_ATTN` runs and voided July `vitest`-corrupted `64K`/`128K` runs are omitted.
- **Open items:** `Sly 1.15.1` on 27B, `Sly 1.14.1` `100K+` `n >= 2`, `Radiance 2.3.0` `n >= 2` and `i8` KV KLD, and `Sly 1.6.0` lookup-draft causation (`108–203` tok/s) remain open.

---

## Appendix A — Milestone data by depth and condition

*All figures below are `MEASURED` in the linked campaign JSONL logs unless marked `INFERRED` or `n=1`.*

### Table A1. July `llama.cpp` Vulkan `b9950` substrate (`Qwen3.6-27B-MTP-Q4_K_M`, `ctx 65,536`)

| Probe | KV | MTP | `n` | Prefill (tok/s) | Decode (tok/s) | TTFT (s) | Peak VRAM / GTT (MiB) |
|---|---|---:|---:|---:|---:|---:|---|
| `pf-cr8000` (8,130–8,132 tok) | `f16` | 0 | 3 | 830.8 | 29.78 | 9.79 | — |
| `pf-cr32000` (32,263–32,265 tok) | `f16` | 0 | 3 | 756.3 | 27.79 | 42.66 | 21,484 / 469 |
| `pf-cr64000` (62,368–62,369 tok) | `f16` | 0 | 3 | 666.1 | 25.51 | 93.63 | 21,536 / — |
| `warm-cr32000` (identical tail) | `f16` | 0 | 4 | — | — | 3.12 | — |
| `pf-cr32000-q8` | `q8_0` | 0 | 3 | 666.9 (`-11.8%` `INFERRED`) | 28.2 | — | 19,423 / — |
| `pf-cr64000-q8` | `q8_0` | 0 | 3 | 539.0 (`-19.1%` `INFERRED`) | 26.3 | — | 19,765 / — |
| `pf-cr32000-mtp1` | `f16` | 1 | 3 | 716.7 (`-5.2%` `INFERRED`) | 55.22 (`2.0×` `INFERRED`) | 45.02 | 22,949 / 911 |

### Table A2. September depth curves (`Qwen3.8-27B`)

| Arm & configuration | Depth 1 | Depth 2 | Depth 3 | Depth 4 | Power-law exponent / notes |
|---|---|---|---|---|---|
| `hipfire 0.3.0-beta` default (`ROCm 10.0`, `n=5` med) | 18K: 469.0 pf / 21.9 `DFlash` | 37K: 260.5 pf / 17.8 `DFlash` | 55K: 108.7 pf / 11.7 `DFlash` | 73K: 80.5 pf / 11.4 `DFlash` | Prefill exponent `-1.324`, `R² 0.961` |
| `hipfire 0.3.0-beta` `flash_prefill=1` (`DFlash` active, `n=5` med) | 18K: 469.0 pf | 37K: 326 pf | 55K: 232 pf | 73K: 146.7 pf (`1.82×` `INFERRED`) | Prefill exponent `-0.797`, `R² 0.939` |
| `llama.cpp` `f16` vs `q8_0` KV (18K–73K matched) | 18K: 901 / 853 pf | — | — | 73K: 594 / 424 pf | `f16` exponent `-0.294` (`R² 0.992`); `q8_0` exponent `-0.499` (`R² 0.989`) |
| `vllm-radiance 0.9.3` Phase B (`INT4`, `auto` `BF16` KV, `ctx 114,688`, `MTP-3`, `n=3`) | 8K: 1,242.2 pf / 42.11 dec | 20K: 807.4 pf / 43.43 dec | 40K: 768.0 pf / 50.56 dec | 98K: 661.8 pf / 44.32 dec | Decode flat (exponent `+0.035`, `R² 0.208`); 40K crossing point |
| `llama.cpp b10909` (`Q4_K_XL`, `q8_0` KV, `ctx 200K`, `MTP`, `n=3`) | 8K: 890.0 pf / 67.40 dec | 20K: 882.4 pf / 57.43 dec | 40K: 804.8 pf / 49.48 dec | 98K: 636.6 pf / 35.43 dec | Decode decay (exponent `-0.257`, `R² 0.965`) |

### Table A3. October `Sly 1.6.0` & `1.9.1` depth curves + November `n=1` capped-clock smoke (`Qwen3.8-27B`)

| Campaign / arm | Depth 1 | Depth 2 | Depth 3 | Depth 4 | Notes |
|---|---|---|---|---|---|
| `Sly 1.6.0` `Quark-MXFP4` `AR` (150K, `n=2`, clean `rep 1`) | 8K: 2,845 pf / 33.8 dec | 20K: 2,574 pf (JIT `rep 0`: 1,870) | 40K: 2,291 pf (JIT `rep 0`: 1,987) | 136K: 1,500 pf / 17.9 dec | Slower-rep `p50` prefill exponent `-0.206` (`R² 0.845`, includes JIT hits); `AR` decode exponent `-0.227` (`R² 0.924`) |
| `Sly 1.6.0` `+ DFlash2 k=7` (150K, `n=2`, 2-rep means) | 8K: 2,645 pf (`rep 0/1`: 2,502/2,788) / 136.6 dec | 20K: 2,640 pf | 40K: 2,356 pf | 136K: 1,499 pf / 100.5 dec | 30,442 MiB peak; conv 108–203 tok/s |
| `Sly 1.9.1` `RedHat MXFP4 DFlash2 k=7` (262K, `δ 0`, `n=2`) | 10K: 3,236 pf / 100.2 dec | 50K: 2,797 pf / 73.9 dec | 100K: 2,416 pf / 93.9 dec | 145K: 2,125 pf / 80.5 dec | 27.15 → 22.53 verify steps/s (36.8 → 44.4 ms/step; step-rate exponent `-0.068` `INFERRED`); 0 documented faults on `kernel 7.0.0-38-generic` without `HIP_FORCE_DEV_KERNARG=0` |
| `Sly 1.9.1` `RedHat MXFP4 MTP k=4` (262K, `δ 0`, `n=2`) | 10K: 62.8 dec | 50K: 73.7 dec | 100K: 73.0 dec | 145K: 68.0 dec | 51–54 ms/step |
| `Sly 1.9.1 → 1.14.1` (`n=1` smoke, capped clocks) | 8K cold: 3,351 → 3,382 pf (86.6 → 91.1 dec) | 10.7K conv turn (turn 0, cold): 3,262 → 3,337 pf (60.7 → 58.8 dec) | — | — | Serving VRAM 31,425 → 29,044 MiB (`-2,381 MiB` `INFERRED`) |
| `Radiance 1.17.0 → 2.3.0` (`IQ4R-L-V4`, `n=1`, capped clocks) | 8K cold: 2,739 → 2,751 pf (49.1 → 52.4 dec) | 10.4K conv turn (turn 0, cold): 2,614 → 2,256 pf (`-13.7%` `INFERRED`; 81.3 → 72.3 dec) | — | — | `2.3.0` forces `i8` KV; VRAM 32,188 → 31,872 MiB (`-316 MiB` `INFERRED`) |

---

## Appendix B — Verified launch configurations

**`Sly vLLM` (`sly-redhat/redhat-mxfp4-dflash` + `sly-official/_engine.env`, `RedHatAI/Qwen3.8-27B-MXFP4` rev `16a86728`, pinned `1.9.1-rocm10.1` or `1.14.1-rocm10.1`; earlier stages used `llama.cpp` `961e4b26a` / `6fdd0ac` and `hipfire` `800ddf7`):**

- **Host wrapper variables & settings-file split:** `sly-official/_engine.env` maps `RADIANCE_CACTUS_DELTA=${CACTUS_DELTA:-0}`, so operators pass `CACTUS_DELTA=0` in the host environment (exported automatically by `start_redhat_27b.sh`; default `0` since `2026-11-28`, whereas October runs explicitly passed `CACTUS_DELTA=0` against the `0.5` image default). `start_redhat_27b.sh` reads `MAXLEN`, `PORT`, and served name from the host `settings-redhat.json` file; `serve_vllm.sh` runs standalone without that file when given explicit `PROFILE`, `MAXLEN`, `MAXSEQS`, and `CACTUS_DELTA=0`.
- **October vs November context/concurrency split:** October `2026-10-30` `δ 0` depth sweeps and blind-review runs used `--max-model-len 262000 --max-num-seqs 1` without `HIP_FORCE_DEV_KERNARG=0` (`kernel 7.0.0-38-generic`; earlier `2026-10-30` `δ 0.5` depth sweeps used `110000`); from `2026-11-09/10` (`27b.conf`) and `2026-11-17` (`sly-official/_engine.env`), production and November `1.14.1` smoke runs use `--max-model-len 260000 --max-num-seqs 2` with `HIP_FORCE_DEV_KERNARG=0` restored defensively.
- **Container environment:** `HIP_FORCE_DEV_KERNARG=0`, `HIP_VISIBLE_DEVICES=0`, `GPU_MAX_HW_QUEUES=1`, `RADIANCE_CACTUS_DELTA=0`, `RADIANCE_MXFP4=1`, `RADIANCE_MXFP4_W4A8=1`, `RADIANCE_MXFP4_W4A8_MIN_M=0`, `RADIANCE_MXFP4_DECODE_MAX_M=128`, `RADIANCE_MXFP4_SANITIZE=0`, `RADIANCE_MXFP4_A_TILED_MIN_M=513`, `RADIANCE_MXFP4_WPERM=1`, `RADIANCE_MXFP4_WIDE_MAX_M=192`, `RADIANCE_ADAPTIVE_WIDTH=perseq`, `RADIANCE_KV_GROUP_SIZE=8`, `RADIANCE_FUSED_NORM_QUANT=1`, `RADIANCE_LMHEAD_FP8=1`, `RADIANCE_LMHEAD_INT4=1`, `RADIANCE_EMBED_INT8=1`, `RADIANCE_EMBED_BITS=4`.
- **Engine & speculative flags:** `--max-model-len 260000 --max-num-seqs 2 --gpu-memory-utilization 0.93 --kv-cache-dtype fp8 --mamba-ssm-cache-dtype bfloat16 --attention-backend R4D_HYBRID --max-num-batched-tokens 4096 --compilation-config.cudagraph_mode FULL_DECODE_ONLY --compilation-config.cudagraph_capture_sizes '[8,16,24,32,40,48,56,64]' --enable-prefix-caching --no-async-scheduling --speculative-config.method dflash --speculative-config.model /draft --speculative-config.num_speculative_tokens 7 --speculative-config.draft_sample_method probabilistic --speculative-config.attention_backend TRITON_ATTN`.

**Native `Radiance` (`StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad`):**

- **`1.17.0` CLI flags:** `--tp 1 --max-model-len 260000 --kv-cache-dtype fp8 --max-num-seqs 2 --gpu-headroom-mib 596 --reasoning-effort-map high=xhigh` (with `HIP_FORCE_DEV_KERNARG=0`).
- **`2.3.0` `--config` mode:** `serve_radiance.sh` passes the same parameters with `--kv-cache-dtype i8` (`2.x` refuses CLI flags and `fp8` KV on 27B) through a temporary flag-to-YAML translation inside the container and mounts the generated YAML read-only as `--config /config/radiance.yaml`.

---

## Appendix C — Glossary

- **`AR` (Autoregressive decode):** Standard token-by-token generation with speculative decoding disabled (`MTP=0` / no drafter), limited on a single stream by weight- and KV-read memory bandwidth.
- **Cactus `δ` (host `CACTUS_DELTA` → container `RADIANCE_CACTUS_DELTA`):** Speculative rejection tolerance above exact token matching; `CACTUS_DELTA=0` (`RADIANCE_CACTUS_DELTA=0` inside the container) preserves exact target distribution (`stock sampling`), while `δ 0.5` raises draft acceptance at the risk of repetitive token lock-in.
- **`Claude Code` (`claude -p`):** Anthropic's CLI coding agent used in headless mode (`claude -p`) to drive real multi-turn tool-use and code-review sessions.
- **`DFlash` vs `DFlash2`:** Block-parallel speculative draft architectures; `hipfire` tested a 5-layer `DFlash` draft head, while `Sly vLLM` and native `Radiance` run the `DFlash2` (`k=7`) drafter (`syvai/Qwen3.8-27B-DFlash2-W4A16` or merged into `.rad`) proposing 7 draft tokens per verify step.
- **`--gpu-headroom-mib`:** Native `Radiance` flag reserving N MiB of VRAM unclaimed so a shared desktop compositor does not run out of memory (`596` MiB in our 27B launchers vs the `96` MiB default).
- **GTT (Graphics Translation Table):** Host system RAM mapped for GPU use over PCIe when allocations exceed 32,624 MiB physical VRAM (`4.7` GiB swap or system memory spills degrade speed severely during active overflow).
- **`HIP_FORCE_DEV_KERNARG=0`:** ROCm environment toggle forcing HIP kernel launch arguments into host memory rather than GPU device memory over PCIe BAR, avoiding bit-44 memory-fault corruption on `gfx1201`.
- **KLD (KL divergence):** Information-theoretic distance between a quantized checkpoint's next-token probability distribution and a `Q8_0` baseline (0.0 = identical probabilities; lower is closer to reference).
- **KV cache precision (`f16` / `q8_0` / `fp8` / `i8`):** Numerical format of stored key-value attention states across context turns.
- **MTP (Multi-Token Prediction):** Native speculative head bundled inside `Qwen3.6`/`Qwen3.8` weights predicting upcoming tokens alongside the main forward pass.
- **TTFT (Time To First Token):** Wall-clock latency from request submission to the first generated output token, dominated by cold prompt prefill or warm prefix-cache lookup.
- **`τ` (Mean accept length):** Average tokens emitted per speculative verify step (`1 + accepted / drafts` on `Sly` and `Radiance`, up to `k + 1` tokens per step).
- **`W4A8` vs `W4A16`:** Weight and activation numeric precisions; `W4A8` multiplies 4-bit weights against 8-bit (`fp8`) activations on RDNA4 matrix cores (`MXFP4` on `Sly`), whereas `W4A16` dequantizes 4-bit weights to 16-bit (`bf16`/`fp16`) activations (used by host `vLLM` / `vllm-radiance` `INT4`).
