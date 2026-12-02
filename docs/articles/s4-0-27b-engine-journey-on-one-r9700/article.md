<!-- article
id: S4.0
version: 1
updated: 2026-12-02
published: none
skeleton: notes/plans/2026-12-01-27b-engine-journey-draft-outline.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# Four Engines, Two Model Generations, One 32 GB GPU: Dense 27B Serving from July to November 2026

**Moving a 27B coding workflow from July's `Qwen3.6-27B` (27.8 tok/s autoregressive and 55.2 tok/s with same-file MTP at 32K) to October's `Qwen3.8-27B` (80.5 tok/s with `DFlash2` at 145K) combined a model-generation upgrade, speculative drafting, four serving-runtime transitions, a kernel memory-fault fix, and turning off a lossy speculative sampler—not runtime tuning alone. On quantization fidelity, `MXFP4` carries 7.1×–8.3× (`INFERRED`) higher KL divergence against `Q8_0` than `IQ4R-L-V4` (0.056–0.066 vs 0.0079 nats/tok), while head-to-head `n >= 2` long-context depth curves for native `Radiance 2.3.0` (`i8` KV) remain open.**

**Byline:** Dajka Péter (dp-craft) · draft of 2026-12-02 · measurements taken July–November 2026

> **Hardware and software timeline on this host:** One self-purchased AMD Radeon AI PRO R9700 (`gfx1201`, 32,624 MiB reported VRAM / ~31.86 GiB usable `CLAIMED`), Ryzen 5 3600 CPU, 31 GB system RAM (4.7 GiB swap present by November; none in July). Ubuntu 24.04 progressed from kernel 6.17 with `ROCm 7.x` and Vulkan (`llama.cpp b9950`) in July, through `ROCm 7.13` and `ROCm 10.0` (`HIP 7.15`) in September, to `ROCm 10.1` (`kernel 7.0.0-38-generic`, with `kernel 7.0.0-34-generic` kept for the October 23 `Sly 1.6.0` `HIP_FORCE_DEV_KERNARG=0` fault-isolation proof) in October and November. Power was capped at 210 W during September–October throughput sweeps; the late-November `n=1` upgrade smoke ran under owner-capped clocks (2350 MHz GFX / 875 MHz memory). **Model split:** July evaluated `Qwen3.6-27B`; September through November evaluated `Qwen3.8-27B`.
>
> **Disclosure:** All hardware was self-purchased by the author. There is no affiliation, sponsorship, or material connection with AMD, `llama.cpp`, `hipfire`, `vLLM`, Sly, Radiance, or the model publishers. All benchmark harnesses, analysis, and articles are independent work by the author; drafts were written with an LLM agent (Claude) from committed benchmark reports in the public repository ([`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700)) and edited and approved by the author (Dajka Péter / dp-craft).

---

## Summary

Between July and November 2026, we moved a dense 27B coding-agent stack on a single 32 GB AMD Radeon AI PRO R9700 across six serving engines spanning two model generations: `llama.cpp` Vulkan (`b9950`) on `Qwen3.6-27B`, then `hipfire 0.3.0-beta`, host `vLLM 0.29.0`, `vllm-radiance 0.9.3`, `llama.cpp b10909`, `Sly vLLM 1.6.0`–`1.14.1`, and native `Radiance 1.17.0`–`2.3.0` on `Qwen3.8-27B`. In July (`Qwen3.6-27B`), `llama.cpp b9950` delivered 756.3 tok/s prefill / 27.8 tok/s autoregressive (`AR`) decode and 716.7 tok/s prefill / 55.2 tok/s with same-file `MTP` at 32K, while spilling 1,551–2,841 MiB to GTT near 133K; in September (`Qwen3.8-27B`), `llama.cpp b10909` (`Q4_K_XL`, `q8_0` KV, `ctx 200,000`, `MTP`) faded from 67.40 to 35.43 tok/s by 98K, `hipfire` stalled past 32,768 tokens with zero multi-agent prefix caching and 7/19 (37% `INFERRED`) wedged draft-free boots, and `vllm-radiance 0.9.3` proved flat decode (42.11 → 44.32 tok/s across 8K–98K). In October (`Qwen3.8-27B`), `Sly vLLM 1.6.0` proved `HIP_FORCE_DEV_KERNARG=0` eliminated bit-44 PCIe BAR memory faults (`3/3` clean four-turn sessions on `kernel 7.0.0-34-generic`), and `Sly vLLM 1.9.1` (running on `kernel 7.0.0-38-generic` without `HIP_FORCE_DEV_KERNARG=0`, 0 documented faults before defensive restoration on `2026-11-17`) paired `MXFP4`, `fp8` KV, `DFlash2` (`k=7`), and `CACTUS_DELTA=0` (container `RADIANCE_CACTUS_DELTA=0`) to sustain 80.5 tok/s decode and 2,125 tok/s prefill at 145K inside a 262,000-token ceiling. In November, `MXFP4` showed 0.056–0.066 KLD versus 0.0079 for `IQ4R-L-V4`, while an `n=1` capped-clock smoke showed `Sly 1.14.1` saving 2,381 MiB (`INFERRED`) serving VRAM over `1.9.1` and `Radiance 2.3.0` dropping 10.4K conversation-turn prefill 13.7% (`INFERRED`) behind `1.17.0` under forced `i8` KV.

## Key milestone table

*Values in this table and throughout the Results sections are `MEASURED` in the linked committed campaigns unless tagged inline as `INFERRED` or `CLAIMED`.*

| Stage & date | Model / checkpoint | Engine & runtime | KV / ctx / spec | Prefill (tok/s) | Decode (tok/s) | Peak VRAM / outcome | Provenance |
|---|---|---|---|---:|---:|---|---|
| July `2026-07-13` | `Qwen3.6-27B-MTP` (`Q4_K_M`, GGUF) | `llama.cpp` Vulkan `b9950` (`n=3`) | `f16` / `65,536` / `AR` (`MTP=0`) at `32K` | `756.3` | `27.8` | `21,484` MiB (`469` MiB GTT) | [`2026-07-13-0733`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md) |
| July `2026-07-13` | `Qwen3.6-27B-MTP` (`Q4_K_M`, GGUF) | `llama.cpp` Vulkan `b9950` (`n=3`) | `f16` / `65,536` / `MTP-1` at `32K` | `716.7` | `55.2` | `22,949` MiB (`+1,465` MiB `INFERRED` vs AR) | [`2026-07-13-0733`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md) |
| Sept `2026-09-10` | `Qwen3.8-27B` (`mq4-pro`, `16.46` GB) | `hipfire 0.3.0-beta` `ROCm 10.0` (`n=5` med) | `q8_0` / `flash_prefill=1` / `DFlash` at `73K` | `146.7` | `11.4` (`DFlash`; AR `23.2`) | `4.0×` (`INFERRED`) slower than `llama.cpp f16` (`594`); 0 prefix cache | [`2026-09-10-0100`](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md) |
| Sept `2026-09-11` | `RedHatAI/Qwen3.8-27B-INT4` (`W4A16`) | Host `vLLM 0.29.0` (`TRITON_ATTN`) | default / no spec at `32K` | `222.4` | `14.12` | `147.3` s TTFT; `68.7%` attention cost | [`2026-09-11-2047`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-11-2047-vllm-qwen38-27b-int4.md) |
| Sept `2026-09-12` | `Qwen3.8-27B` (`INT4` / `MTP-3`) | `vllm-radiance 0.9.3` (`n=3`) | `auto` (`BF16`) / `114,688` / `MTP-3` at `98K` | `661.8` | `44.32` | Flat decode (exponent `+0.035`), `+25%` (`INFERRED`) over `llama.cpp b10909` (`35.43`) | [`2026-09-12-1535`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md) |
| Oct `2026-10-22` | `Qwen3.8-27B-Quark-AWQ-MXFP4` | `Sly vLLM 1.6.0` `ROCm 10.1` (`n=2`) | `fp8` / `150,000` / `DFlash2 k=7`, `Cactus 0` (greedy) at `136K` | `1,499` | `100.5` | `30,442` MiB peak; `0` faults (`150K` `DFlash2`), `1` (`150K` AR) + `1` (`170K`), `2` across `84` reqs; `2026-10-23` `HIP_FORCE_DEV_KERNARG=0` fixed (`3/3` on `kernel 7.0.0-34-generic`) | [`2026-10-22-1406`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md) |
| Oct `2026-10-30` | `RedHatAI/Qwen3.8-27B-MXFP4` | `Sly vLLM 1.9.1` (`kernel 7.0.0-38-generic`, no `HIP_FORCE_DEV_KERNARG=0`, `n=2`) | `fp8` / `262,000` / `DFlash2 k=7`, `δ 0` at `145K` | `2,125` | `80.5` | `0` documented faults on `kernel 7.0.0-38-generic`; `100.2` decode at `10K` | [`2026-10-30-2232`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth.md) |
| Nov `2026-11-27` (`n=1` smoke) | `RedHatAI` `MXFP4` vs `IQ4R-L-V4` `.rad` | `Sly 1.14.1` vs `Radiance 2.3.0` (capped clocks, `n=1`) | `fp8` vs `i8` / `260,000` / `DFlash2 k=7` at `~10.5K` conv turn (cold) | `3,337` vs `2,256` | `58.8` vs `72.3` | Sly `29,044` vs Rad `31,872` MiB (`−2,828` MiB `INFERRED`); `8K` cold `3,382`/`91.1` vs `2,751`/`52.4` | [`2026-11-27-1417`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-11-27-1417-sly-radiance-upgrade-27b-inkling.md) |

## Why this journey matters

An interactive coding agent running on one 32 GB workstation card holds a live repository transcript spanning 32,000 to 150,000 tokens across dozens of tool calls. Every turn stresses four coupled constraints on a 32,624 MiB (~31.86 GiB `CLAIMED`) GPU: prefill throughput determines whether a cache miss waits 43 seconds or 9 seconds; speculative decoding determines whether generation feels stuck near the ~28 tok/s autoregressive (`AR`) memory-bandwidth ceiling or reaches 80–100 tok/s; prefix caching determines whether switching files or subagents re-reads the prompt from token zero; and VRAM headroom determines whether loading 15–19 GB of weights plus long-context KV state stays inside device memory or spills across PCIe into system RAM. Moving from one engine to another rarely traded raw speed cleanly—nearly every move shifted which constraint broke first.

## Setup

Every runtime benchmark drove a single local Radeon AI PRO R9700 (`gfx1201`) in exclusive GPU mode, unloading any competing server and checking free VRAM before booting.

**Engine family tree and model architecture:**
- **Standalone engines (non-vLLM):** `llama.cpp` (C++/GGUF, Vulkan/RADV and ROCm/HIP backends), `hipfire` (standalone HIP runtime with `.mq4-pro` weights and its own configuration daemon), and native `Radiance` (`stilldeadcode/radiance`, single-file `.rad` runtime with no Python or vLLM stack).
- **`vLLM`-family engines (Python/Hugging Face checkpoints):** host `vLLM 0.29.0` (upstream ROCm Python venv), `vllm-radiance 0.9.3` (`stilldeadcode/vllm-radiance`, `vLLM 0.27.1` plus hand-written `libr4d` `gfx1201` kernels), and `Sly vLLM` (`ghcr.io/slybase/vllm-sly-radiance`, `SlyBase`'s fork adding `MXFP4` `W4A8`, `DFlash2`, and Cactus acceptance).
- **Target hybrid model geometry (`Qwen3.6-27B` / `Qwen3.8-27B`):** both 27B checkpoints use a 64-layer hybrid architecture combining 48 `Gated-DeltaNet` linear-attention (Mamba-family recurrent state) layers with 16 full-attention layers (`head_dim` 256, 4 KV heads, 24 query heads, 6:1 GQA), which governs both KV-cache sizing and Mamba-state block alignment.

Five chronological stages span those runtimes:

1. **July (`llama.cpp` Vulkan `b9950` / commit `961e4b26a`):** served `Qwen3.6-27B-MTP-Q4_K_M.gguf` and sibling July quality quants (`UD-Q4_K_XL`, `Q5_K_M`, `Q6_K`, `Qwopus3.6-27B-v1-preview-Q4_K_M`, plus `Q4_K_S` in the `2026-07-10` tuning baseline) on Ubuntu 24.04 kernel 6.17, `-ub 2048 -b 4096 -fa on`, `ctx 65,536` (163,840 for `~132.9K` stress).
2. **September (`hipfire 0.3.0-beta` / `800ddf7`):** evaluated `qwen3.8-27b.mq4-pro` (16.46 GB) against `llama.cpp` (`6fdd0ac`) `Q4_K_XL` across `ROCm 7.13` and `ROCm 10.0` (`HIP 7.15`) at 210 W TDP.
3. **September (`vLLM 0.29.0`, `vllm-radiance 0.9.3`, and `llama.cpp b10909`):** host `vLLM 0.29.0` served `RedHatAI/Qwen3.8-27B-INT4` (`W4A16`, 4-bit weights with 16-bit activations) with `TRITON_ATTN`; `vllm-radiance 0.9.3` served `INT4` with `MTP-3`, `auto` (`BF16`) KV, and `ctx 114,688` in Phase B against September `llama.cpp b10909` (`ctx 200,000`, `q8_0` KV), following an earlier `ctx 36,864` / `R4D+MTP8` evaluation.
4. **October (`Sly vLLM 1.6.0`–`1.9.1`, `ROCm 10.1`):** `1.6.0` tested `amd/Qwen3.8-27B-Quark-AWQ-MXFP4` (`W4A8`, 4-bit weights with 8-bit `fp8` activations) with `fp8` KV, `syvai/Qwen3.8-27B-DFlash2-W4A16` (`k=7`), and `Cactus 0` (`sly-radiance` profile, greedy draft in `150K`/`170K`) at `ctx 150,000` and `170,000`; after diagnosing PCIe kernarg faults with `HIP_FORCE_DEV_KERNARG=0` (`3/3` clean `1.6.0` sessions on `kernel 7.0.0-34-generic`), `1.8.1` and `1.9.1` ran `RedHatAI/Qwen3.8-27B-MXFP4` (`16a86728`) on `kernel 7.0.0-38-generic` (without `HIP_FORCE_DEV_KERNARG=0`) at `ctx 110,000` and `262,000` with `R4D_HYBRID`, `FULL_DECODE_ONLY` graphs, `froggeric-v22.5` / `v22.5-sly2` chat templates (`dp-sharp` in the November 4 baseline and `sharp` in the blind code-review runs), and Cactus `δ 0.5 / δ 0` (plus `δ 0.3` in the blind-review sweep).
5. **Mid-to-late November (KLD + `Sly 1.14.1` + `Radiance 2.3.0`):** 12-arm KLD fidelity audit at `128 × 32` positions against `Q8_0`, followed by an `n=1` capped-clock (2350 MHz GFX / 875 MHz memory) smoke upgrade comparing `Sly 1.9.1 → 1.14.1` (`MXFP4`) and native `Radiance 1.17.0 → 2.3.0` (`StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad`, 260,000 ctx / 2 seqs, `--gpu-headroom-mib 596`).

Exact flags and environment recipes are collected in Appendix B.

## Method

Throughout this article, `MEASURED` marks numbers observed directly in committed campaign logs and hardware telemetry, `INFERRED` marks computed ratios, percentage deltas, or out-of-range power-law projections derived from those runs, and `CLAIMED` marks hardware specifications, external release notes, or model-card assertions not independently re-timed in our harness.

Throughput sweeps measured unique cold prompts (`codereview-8000` through `codereview-150000`, 256 generated tokens in the core depth sweeps, and 512 to 2,048 in dedicated long-output or smoke probes) and thinking-heavy decode (`thinking-hard`), separated from multi-turn warm prefix reuse (identical shared prefixes or growing conversations). Quality and agentic runs tracked deterministic pass rates on fixed coding tasks (64K, 128K, `~132.9K`), end-to-end wall time and completion on real multi-turn coding-brief review and repair sessions (the blind review step preceding comparison with the reference review), and KL divergence across 12 quantized arms against a `Q8_0` reference (`128 × 32` token positions).

Two classes of invalidated data were quarantined and excluded from every comparison: early `ROCM_ATTN` fallback rows on host `vLLM 0.29.0` (known broken attention path), and early July `64K`/`128K` runs corrupted by a workspace `vitest` bug (replaced by the clean re-graded July dataset). What was **not** covered: we never benchmarked `Sly 1.15.1` on dense 27B (even though `start_redhat_27b.sh` pointed at `1.15.1` on `2026-11-28`), we have no `n >= 2` depth curve past 10K or `i8` KLD check for `Radiance 2.3.0`, and we did not test multi-GPU scaling.

---

## Results

### 1. July `llama.cpp` `b9950` doubled 32K decode with MTP (716.7/55.2 vs 756.3/27.8 tok/s), while `q8_0` KV failed prefill

Vulkan `b9950` became our July substrate because ROCm alternatives could not yet serve dense 27B: early `vLLM 0.19.1` on `ROCm 7.13` failed to load 27B `g32` weights (`Group size (32) not supported by ConchLinearKernel`), while `llama.cpp` `b9950` ROCm/HIP crawled at 8.06–8.23 tok/s across 4K–12K before we aborted its 32K probe near 25 minutes—leaving Vulkan `~92×` (`INFERRED`: 756.3 tok/s at 32K vs 8.23 tok/s across 4K–12K) faster.

On `Qwen3.6-27B-MTP-Q4_K_M` (`ctx 65,536`, `f16` KV, `n=3`), autoregressive (`AR`, no speculative drafting) cold prefill fell mildly with depth while decode held steady: 830.8 tok/s prefill (9.79 s TTFT, 29.78 tok/s decode) at 8K (8,130–8,132 tokens), 756.3 tok/s (42.66 s TTFT, 27.79 tok/s decode, 21,484 MiB peak VRAM) at 32K (32,263–32,265 tokens), and 666.1 tok/s (93.63 s TTFT, 25.51 tok/s decode, 21,536 MiB VRAM) at 64K (62,368–62,369 tokens). Three operational findings emerged at 32K–64K:

- **Same-file `MTP` doubled 32K decode (27.8 → 55.2 tok/s, `2.0×` `INFERRED`):** at `n=3`, speculative verification lifted decode from 27.79 to 55.22 tok/s at a `-5.2%` (`INFERRED`) prefill cost (756.3 → 716.7 tok/s, 42.66 → 45.02 s TTFT) and `+1,465 MiB` (`~1.4 GiB` `INFERRED`) peak VRAM (21,484 → 22,949 MiB; GTT 469 → 911 MiB).
- **Warm prefix reuse cut 32K TTFT `13.7×` (42.66 → 3.12 s `INFERRED`):** identical follow-up turns (`n=4` warm vs `n=3` cold) bypassed prompt re-evaluation almost completely, and adding `--cache-reuse 256 --cache-ram 8192` matched that speed (42.70 s cold vs 3.11 s warm).
- **`q8_0` KV failed our `≤5%` prefill-loss threshold:** quantizing KV dropped prefill by `-11.8%` (`INFERRED`) at 32K (756.3 → 666.9 tok/s) and `-19.1%` (`INFERRED`) at 64K (666.1 → 539.0 tok/s), while saving only `~2.0 GiB` (`-2,061 MiB` `INFERRED`, 21,484 → 19,423 MiB) and `~1.7 GiB` (`-1,771 MiB` `INFERRED`, 21,536 → 19,765 MiB) with trivial decode gain (27.8 → 28.2 and 25.5 → 26.3 tok/s).

Quality sweeps on `Qwen3.6-27B` established two rules: cap thinking budgets near 2,048–4,096 tokens, and expect `llama.cpp` to spill safely into GTT near full VRAM:

- **Shallow tuning (~50–100 tokens, `n=1`, temperature 0.6):** every capped budget (512–2,048 tokens) scored 100% on 11 deterministic tasks with 0% runaways, whereas uncapped `MTP`-on cells hit 7.1% runaways (2,957, 3,690, and 3,746 thinking tokens) compared to 0% uncapped with `MTP` off (`Qwopus3.6-27B-v1-preview-Q4_K_M`, 1,736 thinking tokens). (Our July archive later added `2026-12-01` errata clarifying that its `2.25×` figure crossed 70.3 vs 31.1 tok/s across those two checkpoints and that shallow prompts do not transfer to deep contexts.)
- **Cleanly re-graded 64K and 128K runs (`n=2`):** `unsloth` `Qwen3.6-27B-MTP` (`f16` KV) scored 68% / 75% / 79% at 64K and 68% / 73% / 73% at 128K across 1,024 / 2,048 / 4,096-token reasoning budgets, while `q8_0` KV at 128K dropped mean score 2 points (73% → 71%) yet collapsed `lru-cache` (78 → 47 on `unsloth`, 66 → 45 on `Qwopus3.6-27B-v1-preview-Q4_K_M`).
- **Deep stress at `~132.9K` (`ctx 163,840`, `n=15` per cell):** raising the budget from 4,096 to 16,384 tokens bought `+0.3` percentage points (78.3% → 78.6%, paired `t=0.37`, `sd 1.8`, not significant) while adding `+59.8 s` (`~60 s`, 156.9 → 216.7 s) per call, and quant differences (`Q4_K_M` 78.3%, `UD-Q4_K_XL` 69.8%, `Q5_K_M` 76.5%, `Q6_K` 80.9%) fell within paired noise (`|t| ≤ 1.98 < 2.776` critical). All 14 `163,840`-ctx cells spilled 1,551–2,841 MiB into host GTT (`Q5_K_M` `f16` reached 31,918 MiB VRAM plus 2,841 MiB GTT with 0 crashes).

> **FIGURE F1 (spec, not drawn yet):** July `llama.cpp` Vulkan `b9950` substrate tradeoffs on `Qwen3.6-27B`: prefill degradation across 8K/32K/64K (`f16` vs `q8_0` KV `-11.8%` / `-19.1%` `INFERRED`), 32K cold-vs-warm TTFT (42.66 → 3.12 s, `13.7×` `INFERRED`), and MTP 32K decode vs VRAM (27.8 → 55.2 tok/s, `2.0×` `INFERRED`, `+1,465 MiB` `INFERRED`).

---

### 2. September brought short-prompt wins, deep cliffs in `hipfire`, Blackwell bottlenecks in host `vLLM`, and flat decode in `vllm-radiance 0.9.3`

We moved to `Qwen3.8-27B` in September looking for better long-context decode than September `llama.cpp b10909` (`Qwen3.8-27B-UD-Q4_K_XL`, `q8_0` KV, `ctx 200,000`, `MTP`: 67.40 → 35.43 tok/s by 98K) and full OpenAI-compatible serving without Vulkan's deep-context slope. What we found split into three lessons.

**`hipfire 0.3.0-beta` won short bursts (120.00 tok/s) and failed deep agentic work.** On `ROCm 7.13` (`2026-09-10`, predating our `ROCm 10.0` data), `hipfire` (`qwen3.8-27b.mq4-pro`, 16.46 GB) decoded short non-reasoning 512-cap prompts at 120.00 tok/s versus 66.32 tok/s on `llama.cpp` `Q4_K_XL` (`+81%` `INFERRED`, median of 3; coding turn 150.30 vs 63.50 tok/s, 1.55 vs 3.27 s), and a `ROCm 10` run with `CASK` eviction disabled (sidecar unset) reached 156.9 tok/s with no matched `llama.cpp` baseline. Once prompts grew, every advantage flipped: at 3K in / 10K out both engines tied (202.0 vs 199.4 s), and across 18K–73K on `ROCm 10.0`, `llama.cpp + MTP` decoded 55.9 / 63.2 / 54.6 / 41.4 tok/s while `hipfire` with its 5-layer `DFlash` head collapsed to 21.9 / 17.8 / 11.7 / 11.4 tok/s (below plain `AR` 29.5 → 23.2 tok/s).

Default `hipfire` prefill also hit a kernel cliff past 32,768 tokens, and multi-agent caching and stability broke under load:

- **The 32,768-token dispatch cliff:** prefill fell from 469.0 tok/s at 18K to 260.5 / 108.7 / 80.5 tok/s at 37K / 55K / 73K (power-law exponent `-1.324`, `R² 0.961`, medians of 5). Enabling `developer.flash_prefill=1` together with `developer.flash_prefill_min_ctx=1000000` (paired to keep `DFlash` draft-verify passes out of that path, where decode plunged to 6.7 tok/s) lifted 73K prefill `1.82×` (`INFERRED`) to 146.7 tok/s (exponent `-0.797`, `R² 0.939`, superseding an earlier 182.5 single-run outlier). Even fixed, `hipfire` remained `1.9×` (`INFERRED`) slower at 18K (901 vs 469 tok/s) and `4.0×` (`INFERRED`) slower at 73K (594 vs 146.7 tok/s) than `llama.cpp f16` (901 → 594 tok/s, exponent `-0.294`, `R² 0.992`). Out-of-range projections to 164K (`~476` vs `~88` fixed or `~28` default, `INFERRED` at `2.2×` beyond the 73K data) confirmed configuration flags could not reach parity.
- **Zero multi-agent prefix reuse:** alternating 400-character follow-ups between two 70,000-character contexts re-prefilled from token zero in 52.4 s versus 53.4 s cold (`~7 minutes` `INFERRED` at 73K), and `memory.cask.enabled` cost `-47%` / `1.88×` (`INFERRED`) prefill on `ROCm 10`.
- **Silent 37% (7/19 `INFERRED`) draft-free boot wedges:** boots silently froze inside `gemm_gate_up_mq4g256v2_wmma_gfx12_bt12` while `/health` still reported `ok`.

**Host `vLLM 0.29.0` cured attention correctness via `TRITON_ATTN`, then revealed a Blackwell prefill gate.** Switching `RedHatAI/Qwen3.8-27B-INT4` (`W4A16`, no spec) onto `TRITON_ATTN` restored clean 32K decode (14.12 tok/s; 16.17 / 1,085.3 at 512/256), avoiding the quarantined `ROCM_ATTN` path, yet cut 32K prefill to 222.4 tok/s (147.3 s TTFT, `~292 s` total) because `TRITON_ATTN` gated wide prefill tiles exclusively to Blackwell GPUs (68.7% attention cost). Profiling `512+64` counted 963 kernels per step with 22.89 ms of idle gaps inside a 59.0 ms total step (21.85 ms GEMV at `~574 GB/s`; `~19.5 µs` CUDA-graph floor).

**`vllm-radiance 0.9.3` proved flat decode scaling across 8K–98K.** Phase A confirmed `fp8` KV added zero capacity on this hybrid (exact 138,416-token pool match against `auto`) because 3 Mamba groups × `(2+S)` blocks (1.12 GiB draft weights, padding attention block counts 1568 → 1600 → 1648 for `MTP 0/3/8`) pin the attention page size to the Mamba page. Because `fp8` KV bought nothing, Phase B (`n=3` per depth, deployment comparison) ran **`auto` (`BF16`) KV** on `vllm-radiance 0.9.3` (`ctx 114,688`, `INT4`, `MTP-3`) against September `llama.cpp b10909` (`Q4_K_XL`, `q8_0` KV, `ctx 200,000`, `MTP`)—which switched to `q8_0` KV because fitting a 200K context window on a 32 GB card leaves no room for `f16` KV (`28,101` MiB peak VRAM plus `2,283` MiB GTT). Across **8K / 20K / 40K / 98K**, `vllm-radiance 0.9.3` held flat decode at 42.11 / 43.43 / 50.56 / 44.32 tok/s (exponent `+0.035`, `R² 0.208`) while `llama.cpp b10909` slowed monotonically across 67.40 / 57.43 / 49.48 / 35.43 tok/s (exponent `-0.257`, `R² 0.965`). The curves crossed at **40K** (50.56 vs 49.48 tok/s): `llama.cpp` led by `+60%` (`INFERRED`) at 8K, and `vllm-radiance` led by `+25%` (`INFERRED`) at 98K. In the earlier `ctx 36,864` / `R4D+MTP8` evaluation (`2026-09-12-1055`), warm 32K divergent-tail TTFT held at 2.526/2.428 s (cold 44.312 s) versus `llama.cpp` `ctx 200K` at 3.341/3.357 s (cold 38.167 s), while named shallow probes split by workload (`agentic-8000` `+26%` for `vllm-radiance` vs `llama.cpp` `ctx 220K`; `codereview-8000` `+49%` for `llama.cpp`).

> **FIGURE F2 (spec, not drawn yet):** September depth curves on `Qwen3.8-27B`: `hipfire 0.3.0-beta` prefill cliff past 32,768 (exponent `-1.324` vs `-0.797` fixed vs `-0.294` `llama.cpp f16`, 18K–73K) paired with `vllm-radiance 0.9.3` (`auto` KV, exponent `+0.035`) crossing September `llama.cpp b10909` (`q8_0` KV, exponent `-0.257`) at 40K (50.56 vs 49.48 tok/s) across 8K / 20K / 40K / 98K.

---

### 3. October `Sly vLLM 1.6.0`–`1.9.1` brought 145K throughput inside a 262K window once `HIP_FORCE_DEV_KERNARG=0` fixed bit-44 faults (`1.6.0`) and `CACTUS_DELTA=0` stopped agentic loops (`1.9.1`)

`Sly vLLM 1.6.0` (`ROCm 10.1`) combined `MXFP4` `W4A8` (4-bit weights unpacked to 8-bit `fp8` activations), `fp8` KV, `R4D_HYBRID` attention, and `DFlash2` (`k=7`) on `amd/Qwen3.8-27B-Quark-AWQ-MXFP4` (`n=2`, 210 W, `sly-radiance` profile `Cactus 0` with greedy draft sampling):

- **Without drafter (`ctx 150,000`, 433,957-token pool):** clean `rep 1` prefill jumped to 2,845 / 2,574 / 2,291 / 1,500 tok/s across 8K / 20K / 40K / 136K (while the tool's `p50` slower-rep fit of exponent `-0.206`, `R² 0.845`, includes the first-request Triton JIT hits of 1,870 at 20K and 1,987 at 40K). A 131K turn-8 warm request (prefilling 15,084 new tokens on 115,648 cached) dropped TTFT to 15.06 s versus 90.22 s at 136K cold, while `AR` decode stayed at 33.8 → 17.9 tok/s (exponent `-0.227`, `R² 0.924`).
- **With `DFlash2` `k=7` (345,297-token pool, `-20%` `INFERRED`, prefix block 64 → 880 tokens):** cold decode jumped `4.0×` (`INFERRED`) at 8K (33.8 → 136.6 tok/s) and `5.6×` (`INFERRED`) at 136K (17.9 → 100.5 tok/s). Two-rep mean prefill was 2,645 / 2,640 / 2,356 / 1,499 tok/s across 8K / 20K / 40K / 136K (`20K–136K` within `±3%` of baseline clean `rep 1`, with `8K` `rep 1` at 2,788 also matching within `±3%` after a `-10%` `rep 0` dip to 2,502) at 30,442 MiB peak VRAM. Multi-turn conversation decode reached 108–203 tok/s (mean accepted length `τ = 5.68` tokens/step, 66.9% acceptance vs 30.6–52.9% cold—lookup drafting was active, leaving exact causation open), cutting conversation wall time 41% (`INFERRED`, 184.8 → 108.3 s), where 86% of remaining time sat in prefill.
- **At 170K (`MAXLEN 170,000`, `util 0.90`, 332,822-token pool):** VRAM peaked at 30,259 MiB (29.55 GiB) during a 148,642-token prefill and stayed flat at 29,774 MiB through 169,167 tokens (51.1% pool, GTT 64–120 MiB), with fresh 1K thinking decoding at 64.5–66.4 tok/s (`~65` tok/s). Yet two of the three `1.6.0` campaigns suffered hard GPU memory faults under load (`150K AR` and `170K DFlash2`; the `150K DFlash2` campaign had 0 faults in 29 requests): 1 fault at `rep 1` turn 8 in `150K` (402 s) and 1 at `rep 1` turn 7 `~156.4K` in `170K` (387.3 s)—2 faults across 84 requests / 2 of 4 serving boots including the earlier smoke boot.

**Solving the GPU memory faults (`HIP_FORCE_DEV_KERNARG=0` on `Sly 1.6.0`).** Roughly 12 of ~21 earlier `Sly` boots had faulted. Inline GPU pointer logging caught the exact hardware failure: a kernel read at `0x6c94bc6a2000` had cleared bit 44 from the `0x7c930da00000` device-memory kernarg address over the PCIe BAR. Setting `HIP_FORCE_DEV_KERNARG=0` moved kernel arguments to host memory and eliminated the fault on `Sly 1.6.0` (`2026-10-23`, `kernel 7.0.0-34-generic`): `3/3` four-turn `Claude Code` (`claude -p`, our CLI coding-agent harness) sessions ran cleanly (`~8%` `INFERRED` pure-luck chance at the pre-fix `~12/21` fault rate, i.e., a `9/21` survival rate per boot) plus 1 `llama-swap` boot (`~3%` combined `INFERRED`), reaching 111–150 tok/s decode and 2.4–3.0k tok/s prefill. Two boundaries stay open: the clean `HIP_FORCE_DEV_KERNARG=0` proof ran on `Sly 1.6.0` with `kernel 7.0.0-34-generic`, whereas late-October `1.8.1` and `1.9.1` ran on `kernel 7.0.0-38-generic` without `HIP_FORCE_DEV_KERNARG=0` (`0` documented faults during the `2026-10-24`–`2026-11-17` gap before `sly-official` restored the variable defensively on `2026-11-17`).

**Scaling to 262,000 context on `Sly 1.9.1` (`RedHatAI/Qwen3.8-27B-MXFP4`, `δ 0`, `n=2`, temperature 0.2).** Setting host wrapper `CACTUS_DELTA=0` (forwarded to the container as `RADIANCE_CACTUS_DELTA=0` for bit-exact acceptance), `DFlash2` (`k=7`) sustained 100.2 / 73.9 / 93.9 / 80.5 tok/s decode and 3,236 / 2,797 / 2,416 / 2,125 tok/s prefill (prefill exponent `-0.149`, `R² 0.919`) across 10K / 50K / 100K / 145K, beating `MTP` (`k=4`: 62.8 / 73.7 / 73.0 / 68.0 tok/s) at 27.15 → 22.53 verify steps/s (36.8 → 44.4 ms/step; step-rate exponent `-0.068` `INFERRED`, `R² 0.895`) against 51–54 ms/step.

**Reconciling three 10K `Sly` 27B decode numbers.** Reports in this repository cite 122.3, 100.2, and 86.9 tok/s at 10K on `RedHatAI` `MXFP4`; none is a bug, because every one differs on lossy sampling, context budget, temperature, template, or sample size:

- **122.3 tok/s:** `Sly 1.8.1`, `RADIANCE_CACTUS_DELTA=0.5` (lossy speculative acceptance), `ctx 110,000`, `froggeric-v22.5` template, slower of `n=2` reps (later `Sly 1.9.1` with `δ 0.5` and `v22.5-sly2` hit 122.72 tok/s).
- **100.2 tok/s:** `Sly 1.9.1`, `CACTUS_DELTA=0` (`RADIANCE_CACTUS_DELTA=0`, bit-exact stock acceptance), `ctx 262,000`, `v22.5-sly2` template, temperature 0.2, `n=2` mean (91.02 and 109.32 tok/s).
- **86.9 tok/s:** `Sly 1.9.1`, `CACTUS_DELTA=0` (`RADIANCE_CACTUS_DELTA=0`), `ctx 262,000`, `dp-sharp` template, temperature 1.0, `n=3` mean (97.51, 82.54, 80.61 tok/s; 50K/100K means 96.0/82.5 tok/s).

**The Cactus `δ 0.5` loop trap (`+65%` `INFERRED` token rate, `2.4×` `INFERRED` wall time).** On `Sly 1.8.1`, default `δ 0.5` (`h=1` whenever `p ≥ 0.5`) locked multi-turn coding-brief repair sessions into verbatim loops: `0/3` briefs finished in 3 hours across 9 loops (777/1,067 or 72.8% loop windows). Even on `Sly 1.9.1` with fade and acceptance cap (multi-turn blind code-review session, `n=1`, `sharp` template), `δ 0.5` printed tokens 65% (`INFERRED`) faster (92.0 vs 55.8 tok/s) yet took `2.4×` (`INFERRED`) longer overall (5,337 vs 2,182 s), emitted `4.1×` (`INFERRED`) as many tokens (491,925 vs 120,001, spending 49% `INFERRED` / 239,521 tokens across 7 loops), and scored lower (16/38 vs 21/38 for `δ 0`), while `δ 0.3` aborted the blind review outright (`FAILED`, 514 s). Setting `CACTUS_DELTA=0` (`RADIANCE_CACTUS_DELTA=0`) became mandatory in our serving profiles.

> **FIGURE F3 (spec, not drawn yet):** October `Sly 1.9.1` (`δ 0`, `ctx 262,000`) `DFlash2 k=7` vs `MTP k=4` across 10K–145K, annotated with the three 10K decode conditions (122.3 / 100.2 / 86.9 tok/s) and the `δ 0.5` vs `δ 0` blind code-review wall-time and token reversal (5,337 vs 2,182 s).

---

### 4. Mid-to-late November exposed `MXFP4`'s KLD fidelity gap (0.056–0.066 vs 0.0079) and `n=1` trade-offs between `Sly 1.14.1` and `Radiance 2.3.0`

**Quantization format—not serving engine—dictated output fidelity (12 arms + 3 floor re-runs, `128 × 32` positions vs `Q8_0`).** Measured KL divergence stayed flat inside each format across engines: `UD-Q6_K` (0.0045), `StillDeadcode/IQ4R-L-V4` on native `Radiance 1.17.0` with `fp8` KV (0.0079), `UD-Q4_K_XL` (0.0164), all six `MXFP4` arms tightly clustered (0.056–0.066, `7.1×–8.3×` `INFERRED` higher KLD than `IQ4R-L-V4` and `3.4×–4.0×` `INFERRED` above `UD-Q4_K_XL`), and `heretic` (0.089).

**Late-November `n=1` capped-clock upgrade smoke (`2026-11-27`, GFX 2350 MHz / MEM 875 MHz).** Because these numbers are single-run (`n=1`) measurements at owner-capped GPU clocks, we keep them out of comparative headlines and read them only as a smoke gate ahead of full `n >= 2` sweeps:

- **`Sly 1.9.1 → 1.14.1` (`RedHatAI` `MXFP4`, `DFlash2 k=7`, `δ 0`, `n=1`):** on the 8K cold prompt, prefill tied (3,351 → 3,382 tok/s, `+0.9%` `INFERRED`; decode 86.6 → 91.1 tok/s); on the 10.7K cold conversation turn (turn 0, nothing cached), prefill tied (3,262 → 3,337 tok/s, `+2.3%` `INFERRED`; decode 60.7 → 58.8 tok/s). Serving VRAM dropped **2,381 MiB** (`INFERRED`, 31,425 → 29,044 MiB) while removing the boot VRAM spike (32,392 MiB VRAM + 3,661 MiB GTT down to 28,118 MiB). On `2026-11-28`, `start_redhat_27b.sh` switched to `Sly 1.15.1`, which remains untested on dense 27B; `1.14.1` itself still awaits `100K+` `n=2` depth validation.
- **Native `Radiance 1.17.0 → 2.3.0` (`IQ4R-L-V4` `.rad`, `DFlash2 k=7`, 260,000/2, `--gpu-headroom-mib 596`, `n=1`):** `2.x` drops CLI flags in favor of `--config` YAML and refuses `fp8` KV on 27B, forcing `i8` KV. On the 8K cold prompt, prefill tied (2,739 → 2,751 tok/s, `+0.4%` `INFERRED`; decode 49.1 → 52.4 tok/s); on a 10,427-token cold conversation turn (turn 0), `2.3.0` prefill fell `13.7%` (`INFERRED`, 2,614 → 2,256 tok/s; TTFT 3.99 → 4.62 s; decode 81.3 → 72.3 tok/s) with VRAM at 32,188 → 31,872 MiB (`−316 MiB` `INFERRED`). Whether that `-13.7%` (`INFERRED`) gap widens past 10K is open.
- **Cross-engine `n=1` snapshot at capped clocks:** at 8K cold, `Sly 1.14.1` (`MXFP4`, `fp8` KV) led `Radiance 2.3.0` (`IQ4R-L-V4`, `i8` KV) by `+22.9%` (`INFERRED`, 3,382 vs 2,751 tok/s) on prefill and `+73.8%` (`INFERRED`, 91.1 vs 52.4 tok/s) on decode; on the `~10.5K` cold conversation turn (turn 0), `Sly 1.14.1` led prefill `+47.9%` (`INFERRED`, 3,337 vs 2,256 tok/s), **while `Radiance 2.3.0` led decode** (72.3 vs 58.8 tok/s, `-18.7%` `INFERRED` for `Sly`). Across both probes, `Sly 1.14.1` used 2,828 MiB (`INFERRED`) less VRAM (29,044 vs 31,872 MiB), while `IQ4R-L-V4` held its `1.17.0` `fp8`-KV fidelity lead (`0.0079` vs `0.056–0.066` KLD; `2.3.0` `i8` KV KLD awaits re-measurement).

> **FIGURE F4 (spec, not drawn yet):** `Qwen3.8-27B` KLD fidelity ladder across 12 arms (0.0045 `UD-Q6_K`, 0.0079 `IQ4R-L-V4`, 0.0164 `UD-Q4_K_XL`, 0.056–0.066 `MXFP4`, 0.089 `heretic`) paired with `n=1` capped-clock upgrade deltas for `Sly 1.9.1 → 1.14.1` (`-2,381 MiB` `INFERRED` VRAM) and `Radiance 1.17.0 → 2.3.0` (`-13.7%` `INFERRED` 10.4K prefill).

---

## Why it happens

Four hardware and kernel boundaries governed the entire progression on `gfx1201`:

1. **Attention kernel coverage and Blackwell tile gates.** Vulkan WMMA in `llama.cpp` held an even `-0.294` prefill decay exponent (`f16` KV), whereas July `b9950` ROCm prefill fell behind by roughly two orders of magnitude, `hipfire` dropped to a `3.4×` slower legacy attention kernel above 32,768 tokens unless overridden, and host `vLLM 0.29.0` `TRITON_ATTN` excluded RDNA4 from wide prefill tiles meant for Blackwell (68.7% attention time). `Sly` `R4D_HYBRID` and `Radiance` restored wide-tile `gfx1201` prefill.
2. **Activation precision and KV compression (`W4A8` + `fp8` KV vs `W4A16` / `q8_0`).** `Sly` paired `MXFP4` `W4A8` compute with `fp8` KV and fused norms (`RADIANCE_MXFP4_W4A8=1`, `RADIANCE_KV_GROUP_SIZE=8`), pushing prefill to 2,845–3,382 tok/s at 8K–10K without `llama.cpp`'s `-11.8%` to `-19.1%` (`INFERRED`) `q8_0` KV prefill penalty.
3. **Host-visible kernargs over PCIe BAR and lossy Cactus acceptance lock-in.** Storing HIP kernel arguments in device memory exposed a bit-44 hardware read fault on `0x7c930da00000`-range buffers (`0x6c94bc6a2000`), fixed cleanly by `HIP_FORCE_DEV_KERNARG=0` in `Sly 1.6.0`. Meanwhile, Cactus lossy acceptance (`δ 0.5`) biased sampling toward high-probability draft sequences—harmless in single-turn microbenchmarks (122.3 tok/s), destructive in multi-turn coding (49% `INFERRED` loop tokens) where exact stock rejection (`δ 0` via `CACTUS_DELTA=0` / `RADIANCE_CACTUS_DELTA=0`) kept reasoning moving.
4. **Fidelity follows the quantization recipe, not the runtime.** Six `MXFP4` checkpoints produced 0.056–0.066 KLD on both `Sly` and `Radiance`, whereas `StillDeadcode`'s `IQ4R-L-V4` reached 0.0079—confirming that fast `W4A8` kernels pay for aggressive microscaling with measurable logit drift.

## Where each engine lost or stalled

Every candidate failed at least one real constraint on our R9700:

- **`llama.cpp` Vulkan `b9950` (`Qwen3.6-27B`) and `b10909` (`Qwen3.8-27B`):** in July (`b9950`), `q8_0` KV lost `-19.1%` (`INFERRED`) prefill at 64K, all 14 `163,840`-ctx cells spilled 1,551–2,841 MiB to GTT, and `b9950` ROCm/HIP collapsed to `~8.1` tok/s prefill; in September (`b10909`, `Q4_K_XL`, `q8_0` KV, `ctx 200,000`, `MTP`), decode faded from 67.40 to 35.43 tok/s by 98K with 2,283 MiB peak GTT.
- **`hipfire 0.3.0-beta`:** stalled past 32,768 tokens (146.7 vs 594 tok/s `llama.cpp f16` at 73K), carried zero multi-agent prefix cache (52.4 s re-prefill for 400 chars), dropped `DFlash` decode to 11.4 tok/s at 73K, and wedged 37% (`7/19` `INFERRED`) of draft-free boots silently.
- **Host `vLLM 0.29.0`:** quarantined on `ROCM_ATTN` and crawled at 222.4 tok/s prefill / 14.12 tok/s `AR` decode at 32K under `TRITON_ATTN`.
- **`Sly vLLM 1.6.0`–`1.9.1`:** `1.6.0` hit `~12/21` memory faults before `HIP_FORCE_DEV_KERNARG=0`, `1.8.1`/`1.9.1` forced manual removal of Cactus `δ 0.5` (`CACTUS_DELTA=0` / `RADIANCE_CACTUS_DELTA=0`) against 72.8% loop windows in `1.8.1`, and `MXFP4` carried the 0.056–0.066 KLD gap; `1.15.1` lacks a 27B benchmark.
- **Native `Radiance 2.3.0` (`n=1` smoke):** refused CLI flags and `fp8` KV (`i8` forced), ran 31,872 MiB VRAM near full capacity (`2,828 MiB` `INFERRED` above `Sly 1.14.1`), and dropped 13.7% (`INFERRED`) on 10.4K conversation-turn prefill against `1.17.0`.

## Limits

- **Two model generations cannot be blended:** July runs (`Qwen3.6-27B`) and September–November runs (`Qwen3.8-27B`) answer within-era engine questions only; we never re-ran `Sly` on `Qwen3.6-27B` or full 133K coding suites on `Qwen3.8-27B`.
- **Late-November `1.14.1` vs `2.3.0` smoke is `n=1` under capped clocks (2350 MHz / 875 MHz):** sufficient to spot `-2,381 MiB` (`INFERRED`) VRAM savings and `2.3.0`'s `-13.7%` (`INFERRED`) 10.4K prefill dip, insufficient to declare a 200K ranking before `n >= 2` full-depth sweeps run.
- **`HIP_FORCE_DEV_KERNARG=0` stability was proven on `Sly 1.6.0` and `kernel 7.0.0-34-generic`:** `Sly 1.8.1` and `1.9.1` ran on `kernel 7.0.0-38-generic` without it (0 documented faults during `2026-10-24`–`2026-11-17`), and the restored flag on `1.14.1` (`kernel 7.0.0-38-generic`) is defensive rather than backed by a dedicated boot-fault series.
- **Out-of-range extrapolations (`hipfire 164K`) remain `INFERRED`:** fitted on 18K–73K medians (`2.2×` past measured depths), bounding configuration impossibility rather than predicting exact 164K timings.
- **Open KLD and `1.15.1` coverage:** `Radiance 2.3.0` KLD under forced `i8` KV and `Sly 1.15.1` 27B performance are both unmeasured.

## Scoped recommendation

- **For interactive coding agents on one 32 GB R9700 needing 100K–260K windows:** use pinned **`Sly vLLM 1.9.1`** (`ctx 262,000` ceiling, `MAXSEQS=1`, proven through 145K at 80.5 tok/s `n=2`, with 145K–262K unmeasured) or **`Sly vLLM 1.14.1`** (promising `-2,381 MiB` `INFERRED` VRAM upgrade measured at 8K–10.7K `n=1`, pending `100K+` `n=2` validation), serving `RedHatAI/Qwen3.8-27B-MXFP4`, `syvai/Qwen3.8-27B-DFlash2-W4A16` (`k=7`), `fp8` KV, `CACTUS_DELTA=0` (sets container `RADIANCE_CACTUS_DELTA=0`), and `HIP_FORCE_DEV_KERNARG=0`. The current shared 27B window convention (`260,000` / `MAXSEQS=2`, adjusted from `262,000` on `2026-11-09`/`2026-11-10` for compaction headroom) fits inside the already-measured 262K boot budget; avoid `Sly 1.15.1` for benchmarked work until measured.
- **For fidelity-critical 27B work where 0.056–0.066 `MXFP4` KLD is unacceptable:** use native **`Radiance`** with `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad` (0.0079 KLD measured on `1.17.0` `fp8` KV) pinned on `1.17.0` until `2.3.0` `i8` KV KLD and `n >= 2` depth curves finish, keeping `--gpu-headroom-mib 596` (leaving 596 MiB free for the desktop compositor instead of the 96 MiB default).
- **For zero-Docker simplicity or `≤64K` single-stream GGUF workflows:** keep **`llama.cpp` Vulkan (`b9950`+)** with **`f16` KV**, `MTP` enabled, and thinking capped at 2,048–4,096 tokens (`q8_0` KV fails our `≤5%` prefill budget at 32K–64K). Do not deploy `hipfire 0.3.0-beta` or host `vLLM 0.29.0` for 27B agent sessions.

For related engine internals and MoE comparisons across this series, see our deep dives on MoE `Sly` decode flags and context scaling (forthcoming).

## Reproduce

All campaign harnesses, committed `results.jsonl` logs, and launcher scripts live in the public repository [`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700):

- **July `llama.cpp b9950` substrate & depth quality:** [`2026-07-13-0733-27b-serving-substrate`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-07-13-0733-27b-serving-substrate) · [`2026-07-13-1657-27b-quality-at-depth`](https://github.com/dp-craft/r9700/tree/main/campaigns/quality/2026-07-13-1657-27b-quality-at-depth) · [`2026-07-14-0000-hardest-tasks-27b-vs-35b`](https://github.com/dp-craft/r9700/tree/main/campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b)
- **September `hipfire`, host `vLLM 0.29.0`, and `vllm-radiance 0.9.3`:** [`2026-09-10-0100-hipfire-engine-evaluation`](https://github.com/dp-craft/r9700/tree/main/campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation) · [`2026-09-11-2047-vllm-qwen38-27b-int4`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-09-11-2047-vllm-qwen38-27b-int4) · [`2026-09-12-1844-vllm-window-budgets`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-09-12-1844-vllm-window-budgets)
- **October `Sly 1.6.0`–`1.9.1`, kernarg fix, and Cactus loops:** [`2026-10-22-1406-vllm-sly-mxfp4-dflash`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash) · [`2026-10-22-1506-vllm-sly-mxfp4-dflash-170k`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-22-1506-vllm-sly-mxfp4-dflash-170k) · [`2026-10-23-0023-vllm-gpu-fault-solved-hip-kernarg`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-23-0023-vllm-gpu-fault-solved-hip-kernarg.md) · [`2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth) · [`2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops`](https://github.com/dp-craft/r9700/blob/main/docs/findings/agentic/2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops.md)
- **November KLD and `n=1` upgrade smoke:** [`2026-11-09-1825-27b-arms-kld`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-09-1825-27b-arms-kld) · [`2026-11-27-1417-sly-radiance-upgrade-27b-inkling`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling)

Core verified commands (note that `start_redhat_27b.sh` reads `CLAUDE_CODE_MAX_CONTEXT_TOKENS`, port, and served model name from the host `settings-redhat.json` file; use `serve_vllm.sh` directly when running headless without that file—see Appendix B for complete flags):

```bash
# 1. July llama.cpp Vulkan baseline (Qwen3.6-27B)
MODEL=<path-to-Qwen3.6-27B-MTP-Q4_K_M.gguf> BACKEND=vulkan KV=f16 MTP=1 CTX=65536 UB=2048 B=4096 \
  bash stack/serve/llamacpp/serve_llamacpp.sh

# 2a. Standalone Sly vLLM serving (no host Claude settings file needed; pin IMAGE to 1.9.1-rocm10.1 or 1.14.1-rocm10.1)
IMAGE=ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1 \
  PROFILE=sly-redhat/redhat-mxfp4-dflash MAXLEN=260000 MAXSEQS=2 CACTUS_DELTA=0 \
  bash stack/serve/vllm/serve_vllm.sh start

# 2b. Workstation launcher (reads MAXLEN/PORT/MODEL from host settings-redhat.json, exports CACTUS_DELTA=0 + 27b.conf MAXSEQS=2)
IMAGE=ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1 \
  bash stack/serve/vllm/start_redhat_27b.sh serve
```

## Corrections

- **2026-12-01 (July archive errata incorporated):** earlier July public write-ups included a `2.25×` comparison crossing `unsloth` (70.3) and `Qwopus3.6-27B-v1-preview-Q4_K_M` (31.1), rounded MiB-to-GiB conversions slightly (18,707–18,718 MiB = 18.3 GiB; 20,321–20,652 MiB = 19.8–20.2 GiB), and predated deep-context evidence; only the clean re-graded 64K/128K data and `~132.9K` runs are used here.
- **2026-09-10 (`hipfire` post-fix prefill correction):** superseded an initial 182.5 tok/s (`2.27×`) 73K claim drawn from a single high sample with the five-run median 146.7 tok/s (`1.82×` `INFERRED`), and marked `ROCm 7.13` verdicts as superseded by `ROCm 10.0`.
- **Quarantined rows excluded:** broken host `vLLM 0.29.0` `ROCM_ATTN` runs and voided July `vitest`-corrupted 64K/128K scores are omitted completely.
- **Open items retained explicitly:** `Sly 1.15.1` on 27B, `Sly 1.14.1` `100K+` `n >= 2` depth scaling, `Radiance 2.3.0` `n >= 2` depth scaling and `i8` KV KLD, and `Sly 1.6.0` multi-turn lookup-draft causation (108–203 tok/s) remain open.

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

**`Sly vLLM` (`sly-redhat/redhat-mxfp4-dflash` + `sly-official/_engine.env`, pinned `1.9.1-rocm10.1` or `1.14.1-rocm10.1`):**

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
