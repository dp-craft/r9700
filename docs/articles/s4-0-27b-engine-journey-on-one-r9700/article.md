<!-- article
id: S4.0
version: 2
updated: 2026-12-02
published: none
skeleton: notes/plans/2026-12-01-27b-engine-journey-draft-outline.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# Qwen 27B Serving Evolution: From 28 tok/s at 32K to 80 tok/s at 145K on One AMD R9700

**Four Stages, Six Runtimes, Two Model Generations**

*Peter Dajka · 2026-12-02 · independent, self-purchased hardware*

We wanted a dense 27B coding agent running at real repository depth (100K+ tokens) on one self-purchased 32 GB AMD R9700 (32,624 MiB VRAM). In July 2026, our `llama.cpp` Vulkan baseline (`unsloth/Qwen3.6-27B-MTP-GGUF`) delivered 27.8 tok/s autoregressive decode at 32K, or 55.2 tok/s with same-file `MTP`.

Reaching 100K+ took five months across six runtimes (`llama.cpp`, `hipfire`, host `vLLM`, `vllm-radiance`, `Sly vLLM`, native `Radiance`). Along the way we hit a 32K+ prefill cliff, silent GPU hangs behind `/health` `ok`, PCIe BAR bit-44 faults, and a lossy sampler (`Cactus δ 0.5`) that raised raw tok/s 65% while slowing code reviews 2.4× in repetition loops. The speedup combines `Qwen3.6-27B` → `Qwen3.8-27B`, speculative drafting (`AR` → `MTP` / `DFlash2`), and runtime shifts.

By late October, `Sly vLLM 1.9.1` (`RedHatAI/Qwen3.8-27B-MXFP4`, `DFlash2`, `fp8` KV, `CACTUS_DELTA=0`, 262K window) sustained 80.5 tok/s decode and 2,125 tok/s prefill at 145K. November checks left one open tradeoff: `MXFP4` carries 7.1×–8.3× higher KL divergence vs `Q8_0` (0.056–0.066 vs 0.0079) than native `Radiance` running `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad`, whose `2.3.0` (`i8` KV) depth curve remains open.

| Stage & Date | Concrete Model & Quant | Runtime & Key Setting | Context | Prefill (tok/s) | Decode (tok/s) | KLD (vs Q8_0) | Key Takeaway |
|---|---|---|---|---:|---:|---|---|
| Stage 1 · 2026-07-13 | `unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)` | `llama.cpp` `b9950`, `f16`, `AR` (n=3) | 32K | 756.3 | 27.8 | — | Baseline; warm reuse cut TTFT 13.7× (42.66 → 3.12 s) |
| Stage 1 · 2026-07-13 | `unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)` | `llama.cpp` `b9950`, `f16`, `MTP-1` (n=3) | 32K | 716.7 | 55.2 | — | 2.0× decode for +1,465 MiB VRAM |
| Stage 2 · 2026-09-10 | `hipfire qwen3.8-27b.mq4-pro` | `hipfire 0.3.0-beta`, `flash_prefill=1`, `DFlash` | 73K | 146.7 | 11.4 | — | Cliff >32,768 tok; 0 cache; 7/19 wedged |
| Stage 2 · 2026-09-11 | `RedHatAI/Qwen3.8-27B-INT4 (W4A16)` | Host `vLLM 0.29.0`, `TRITON_ATTN`, `AR` | 32K | 222.4 | 14.12 | — | Avoided `ROCM_ATTN`; Blackwell gate 147.3 s TTFT |
| Stage 2 · 2026-09-12 | `RedHatAI/Qwen3.8-27B-INT4 (W4A16)` | `vllm-radiance 0.9.3`, `auto`, `MTP-3` (n=3) | 98K | 661.8 | 44.32 | — | Flat decode (42.11 → 44.32); passed `b10909` at 40K |
| Stage 2 · 2026-09-12 | `unsloth/Qwen3.8-27B-GGUF (UD-Q4_K_XL)` | `llama.cpp` `b10909`, `q8_0`, `MTP` (n=3) | 98K | 636.6 | 35.43 | 0.0164* | Decayed from 67.40 at 8K (+2,283 MiB GTT) |
| Stage 3 · 2026-10-22 | `amd/Qwen3.8-27B-Quark-AWQ-MXFP4 + syvai/Qwen3.8-27B-DFlash2-W4A16` | `Sly 1.6.0`, `fp8`, `DFlash2` (k=7), n=2 | 136K | 1,499 | 100.5 | 0.056–0.066* | 5.6× vs `AR` (17.9); kernarg flag fixed faults |
| Stage 3 · 2026-10-30 | `RedHatAI/Qwen3.8-27B-MXFP4 + syvai/Qwen3.8-27B-DFlash2-W4A16` | `Sly 1.9.1`, `fp8`, `DFlash2`, `CACTUS_DELTA=0` | 145K | 2,125 | 80.5 | 0.056–0.066* | 262K ctx, loop-free; 0 faults on `7.0.0-38` |
| Stage 4 · 2026-11-27 | `RedHatAI/Qwen3.8-27B-MXFP4 + syvai/Qwen3.8-27B-DFlash2-W4A16` | `Sly 1.14.1` (260,000/2, n=1†) | 10.7K turn 0 | 3,337 | 58.8 | 0.056–0.066* | Tied `1.9.1` (8K: 3,382/91.1); -2,381 MiB VRAM |
| Stage 4 · 2026-11-27 | `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad` | `Radiance 1.17.0` (`fp8`) → `2.3.0` (`i8`, n=1†) | 10.4K turn 0 | 2,614 → 2,256 | 81.3 → 72.3 | 0.0079* | Best 4-bit KLD (`1.17.0`); `2.3.0` -13.7% turn-0 pf |

*\*KLD vs `unsloth/Qwen3.8-27B-GGUF (Q8_0)` (`f16` KV, Nov 128 × 32): `UD-Q4_K_XL` (`b11448`, `q8_0`) 0.0164; six `MXFP4` arms across `Sly`/`Radiance` 0.056–0.066; `IQ4R-L-V4` 0.0079 (`Radiance 1.17.0` `fp8`; `2.3.0` `i8` open).*
*†Nov 27 n=1 smokes ran at capped clocks (2350/875 MHz) on 8K and ~10.5K turn 0; not comparable to uncapped sweeps.*

---

## Stage 1 (July 2026): Establishing a Working Baseline on llama.cpp Vulkan

**Goal:** Build a `llama.cpp` baseline on `unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)` (ctx 65,536, `-ub 2048 -b 4096 -fa on`) keeping prefill within 5% of `f16` KV and quality intact past 128K.

ROCm failed 27B in July: `vLLM 0.19.1` failed `g32` weights (`ConchLinearKernel`), while `llama.cpp b9950` ROCm stalled at 8.06–8.23 tok/s (4K–12K) and aborted 32K near 25 minutes. Vulkan proved ~92× faster (756.3 vs 8.23 tok/s, derived).

With `f16` KV (n=3), `AR` held across 8K–64K (830.8 → 666.1 pf; 29.78 → 25.51 dec). Same-file `MTP-1` doubled 32K decode (2.0×) for 5.2% less prefill and +1,465 MiB (~1.4 GiB) VRAM, while warm reuse cut 32K TTFT 13.7× (n=4, `--cache-reuse 256 --cache-ram 8192`). We rejected `q8_0` KV after 11.8% (32K) and 19.1% (64K) prefill losses.

Quality sweeps fixed two rules: cap thinking at 2,048–4,096 tokens (ending 7.1% uncapped `MTP` shallow runaways; `f16` scored 68%–79% at 64K and 68%–73% at 128K vs a 2-point `q8_0` drop) and expect GTT spill past 128K. At ~132.9K (163,840 ctx, n=15), raising the cap 4,096 → 16,384 added +0.3 points (not significant) for +59.8 s while all 14 cells spilled 1,551–2,841 MiB GTT with 0 crashes (Appendix A).

| Concrete Model & Quant | Runtime & Key Setting | Workload / Depth | Prefill (tok/s) | Decode (tok/s) | Outcome / Key Metric |
|---|---|---|---:|---:|---|
| `unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)` | `b9950`, `f16`, `AR` (n=3/4) | 32K cold / warm | 756.3 / — | 27.8 | 21,484 MiB; TTFT 42.66 → 3.12 s |
| `unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)` | `b9950`, `f16`, `MTP-1` (n=3) | 32K cold | 716.7 | 55.2 | 22,949 MiB (911 GTT); 2.0× dec |
| `unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)` | `b9950`, `q8_0`, `AR` (n=3) | 32K / 64K | 666.9 / 539.0 | 28.2 / 26.3 | -11.8% / -19.1% pf (rejected) |
| `unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)` | `b9950`, `f16`, `MTP-1` (n=15) | ~132.9K | — | — | 78.3% vs 78.6%; 1,551–2,841 GTT |

**Why we moved on:** `llama.cpp` Vulkan ran reliably through ~133K, yet decode faded toward 25–35 tok/s at depth and spilled to GTT past 128K without `vLLM` continuous batching.

> **FIGURE F1 (spec, not drawn yet):** `llama.cpp` `b9950` (`Qwen3.6-27B`): 8K–64K `f16` vs `q8_0` prefill (-11.8% / -19.1%), 32K warm TTFT (42.66 → 3.12 s), and `MTP` decode (27.8 → 55.2 tok/s).

---

## Stage 2 (September 2026): Three Dead Ends and One Proof (hipfire, Host vLLM, vllm-radiance)

**Goal:** Beat `llama.cpp b10909` (`unsloth/Qwen3.8-27B-GGUF (UD-Q4_K_XL)`, `q8_0` KV, ctx 200,000, `MTP`: 67.40 → 35.43 tok/s) at depth with ROCm multi-agent serving.

`hipfire 0.3.0-beta` (`qwen3.8-27b.mq4-pro`, 16.46 GB) led short bursts on `ROCm 7.13` (120.00 vs 66.32 tok/s, +81%, median of 3) yet stalled on `ROCm 10.0` (n=5 med). Past 32,768 tokens, prefill hit a 3.4× slower kernel (fitted -1.324 over 18K–73K vs -0.294 on `llama.cpp` `f16`; `flash_prefill=1` left 73K 4.0× behind `llama.cpp` 594 tok/s), while `DFlash` decode fell to 11.4 tok/s (below `AR` 23.2). Alternating turns missed cache (52.4 vs 53.4 s), and 7/19 (37%) draft-free boots wedged behind `/health` `ok`.

Host `vLLM 0.29.0` (`RedHatAI/Qwen3.8-27B-INT4 (W4A16)`, `TRITON_ATTN`) bypassed `ROCM_ATTN` failures yet gated prefill tiles to Blackwell GPUs (147.3 s TTFT, 68.7% attention time). `vllm-radiance 0.9.3` (`auto` `BF16` KV, ctx 114,688, `MTP-3`, n=3) held flat decode across 8K–98K (fitted +0.035), crossing `b10909` (fitted -0.257, 28,101 MiB VRAM + 2,283 MiB GTT) at 40K (+25% at 98K), while proving `fp8` KV saves zero slots because 48 `Gated-DeltaNet` layers pin the 16 full-attention pages (64 total, `head_dim` 256, 4 KV / 24 query heads, 6:1 GQA).

| Concrete Model & Quant | Runtime & Key Setting | Workload / Depth | Prefill (tok/s) | Decode (tok/s) | Outcome / Key Metric |
|---|---|---|---:|---:|---|
| `hipfire qwen3.8-27b.mq4-pro` | `hipfire 0.3.0-beta`, `flash_prefill=1`, `DFlash` | 18K → 73K | 469.0 → 146.7 | 21.9 → 11.4 | Exp -0.797; 7/19 wedged; 0 cache |
| `RedHatAI/Qwen3.8-27B-INT4 (W4A16)` | Host `vLLM 0.29.0`, `TRITON_ATTN`, `AR` | 32K | 222.4 | 14.12 | 147.3 s TTFT; 68.7% attn |
| `RedHatAI/Qwen3.8-27B-INT4 (W4A16)` | `vllm-radiance 0.9.3`, `auto`, `MTP-3` (n=3) | 8K → 98K | 1,242.2 → 661.8 | 42.11 → 44.32 | Flat (+0.035); 138,416 pool |
| `unsloth/Qwen3.8-27B-GGUF (UD-Q4_K_XL)` | `llama.cpp` `b10909`, `q8_0`, `MTP` (n=3) | 8K → 98K | 890.0 → 636.6 | 67.40 → 35.43 | Decayed -0.257; +2,283 MiB GTT |

**Why we moved on:** `vllm-radiance 0.9.3` proved flat decode past 40K, yet `W4A16` `MTP-3` stalled near 44 tok/s inside a 114,688-token cap, pushing us to `W4A8` `MXFP4`, `fp8` KV, and `DFlash2`.

> **FIGURE F2 (spec, not drawn yet):** September `Qwen3.8-27B`: `hipfire` 18K–73K prefill cliff (-1.324 / -0.797 vs -0.294 `llama.cpp`) paired with `vllm-radiance 0.9.3` (+0.035) crossing `b10909` (-0.257) at 40K.

---

## Stage 3 (October 2026): Sly vLLM, W4A8 MXFP4, and the Two Stability Traps

**Goal:** Pair `Sly vLLM` (`ROCm 10.1`) with `MXFP4` (`W4A8`), `fp8` KV, `R4D_HYBRID`, and `DFlash2` (k=7) to pass 145K at 80+ tok/s without faults or loops.

`Sly vLLM 1.6.0` (`amd/Qwen3.8-27B-Quark-AWQ-MXFP4`, n=2, 210 W, `Cactus 0`) broke both ceilings: `AR` prefill hit 2,845 → 1,500 tok/s (turn-8 TTFT 15.06 vs 90.22 s cold) while decode fell 33.8 → 17.9 tok/s. Adding `syvai/Qwen3.8-27B-DFlash2-W4A16` (k=7; pool 345,297, -20%) held prefill within ±3%, multiplied decode 4.0× (8K) and 5.6× (136K), lifted conversations to 108–203 tok/s (`τ = 5.68`, 41% less wall time), and kept 170K VRAM flat at 29,774 MiB (~65 tok/s).

Trap 1 was PCIe BAR bit-44 faults: two of three `1.6.0` campaigns faulted (2 faults / 84 requests, matching ~12 of ~21 earlier boots) on bit-44-cleared reads. Setting `HIP_FORCE_DEV_KERNARG=0` (`1.6.0`, `kernel 7.0.0-34-generic`) gave 3/3 clean `Claude Code` (`claude -p`) runs plus 1 `llama-swap` boot (111–150 tok/s); `1.8.1`/`1.9.1` on `7.0.0-38-generic` saw 0 faults without it before defensive restoration.

`Sly 1.9.1` (`RedHatAI/Qwen3.8-27B-MXFP4`, ctx 262,000, `CACTUS_DELTA=0`, n=2, temp 0.2) scaled across 10K–145K (fitted prefill -0.149; `DFlash2` 36.8 → 44.4 vs `MTP` k=4 51–54 ms/step). Three 10K decode points reflect settings: 122.3 (`1.8.1`, `δ 0.5`, ctx 110,000), 100.2 (`1.9.1`, `δ 0`, ctx 262,000, temp 0.2), and 86.9 (`1.9.1`, `δ 0`, ctx 262,000, `dp-sharp`, temp 1.0, n=3).

Trap 2 was `Cactus δ 0.5` loops: `1.8.1` finished 0/3 briefs in 3 h (72.8% loop windows), and on `1.9.1` blind review (n=1, `sharp`), `δ 0.5` printed 65% faster yet took 2.4× longer, emitted 4.1× more tokens (49% in loops), and scored 16/38 vs 21/38 (`δ 0.3` aborted at 514 s). `CACTUS_DELTA=0` (container `RADIANCE_CACTUS_DELTA=0`) stopped loops.

| Concrete Model & Quant | Runtime & Key Setting | Workload / Depth | Prefill (tok/s) | Decode (tok/s) | Outcome / Key Metric |
|---|---|---|---:|---:|---|
| `amd/Qwen3.8-27B-Quark-AWQ-MXFP4 + syvai/Qwen3.8-27B-DFlash2-W4A16` | `Sly 1.6.0`, `fp8`, `DFlash2` (k=7), n=2 | 8K → 136K | 2,645 → 1,499 | 136.6 → 100.5 | 30,442 MiB; 4.0× / 5.6× vs `AR`; 3/3 clean |
| `RedHatAI/Qwen3.8-27B-MXFP4 + syvai/Qwen3.8-27B-DFlash2-W4A16` | `Sly 1.9.1`, `fp8`, `DFlash2`, `CACTUS_DELTA=0` | 10K → 145K | 3,236 → 2,125 | 100.2 → 80.5 | 262,000 ctx; 36.8 → 44.4 ms/step; 0 faults |
| `RedHatAI/Qwen3.8-27B-MXFP4` (`MTP k=4`) | `Sly 1.9.1`, `fp8`, `MTP`, `CACTUS_DELTA=0` | 10K → 145K | — | 62.8 → 68.0 | 51–54 ms/step vs `DFlash2` |
| `RedHatAI/Qwen3.8-27B-MXFP4 + syvai/Qwen3.8-27B-DFlash2-W4A16` | `Sly 1.9.1`, `Cactus δ 0.5` vs `δ 0` (n=1) | Blind review | — | 92.0 vs 55.8 | `δ 0.5` 2.4× slower (5,337 vs 2,182 s), 16 vs 21 |

**Why we moved on:** `Sly 1.9.1` with `CACTUS_DELTA=0` solved 145K throughput and stability, leaving November to test `MXFP4` fidelity and gate `Sly 1.14.1` and `Radiance 2.3.0`.

> **FIGURE F3 (spec, not drawn yet):** `Sly 1.9.1` (`MXFP4`, `δ 0`, 262,000 ctx) `DFlash2` vs `MTP` (10K–145K), three 10K points (122.3 / 100.2 / 86.9), and `δ 0.5` vs `δ 0` wall time (5,337 vs 2,182 s).

---

## Stage 4 (November 2026): The MXFP4 Fidelity Tax vs Native Radiance

**Goal:** Measure `MXFP4` KLD against `Q8_0` vs GGUF and `.rad` alternatives, then gate `Sly 1.14.1` and `Radiance 2.3.0` via n=1 capped-clock smokes.

Format, not runtime, governed fidelity across 12 arms plus 3 floor re-runs (128 × 32 vs `unsloth/Qwen3.8-27B-GGUF (Q8_0)`): `UD-Q6_K` (0.0045), `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad` (`Radiance 1.17.0` `fp8` KV, 0.0079), and `UD-Q4_K_XL` (0.0164) stayed close to `Q8_0`. Six `MXFP4` arms across `Sly`/`Radiance` clustered at 0.056–0.066 (7.1×–8.3× over `IQ4R-L-V4`, 3.4×–4.0× over `UD-Q4_K_XL`); `heretic` hit 0.089.

A 2026-11-27 n=1 smoke (2350/875 MHz; excluded from headlines) checked both tracks at 260,000/2. `Sly 1.14.1` tied `1.9.1` speed (+0.9% / +2.3% pf) while cutting serving VRAM 2,381 MiB (31,425 → 29,044 MiB) and removing the boot spike (32,392 + 3,661 GTT → 28,118 MiB; `1.15.1` untested). Native `Radiance 2.3.0` (YAML `--config`, forcing `i8` KV) tied `1.17.0` at 8K (+0.4% pf) yet cut 10,427 turn-0 prefill 13.7% (TTFT 3.99 → 4.62 s) at 31,872 MiB (-316 MiB). Cross-engine (n=1), `Sly 1.14.1` led prefill (+22.9% / +47.9%) and VRAM (-2,828 MiB), while `Radiance 2.3.0` led ~10.5K decode (72.3 vs 58.8).

| Concrete Model & Quant | Runtime & Key Setting | Workload / Depth | Prefill (tok/s) | Decode (tok/s) | Outcome / Key Metric |
|---|---|---|---:|---:|---|
| `unsloth/Qwen3.8-27B-GGUF (UD-Q6_K)` | `llama.cpp b11448`, `q8_0` KV | 128 × 32 KLD | — | — | 0.0045 KLD vs `Q8_0` (closest arm) |
| `RedHatAI/Qwen3.8-27B-MXFP4 + syvai/Qwen3.8-27B-DFlash2-W4A16` | `Sly 1.9.1` → `1.14.1` (260,000/2, n=1) | 8K / 10.7K turn 0 | 3,351→3,382 / 3,262→3,337 | 86.6→91.1 / 60.7→58.8 | 0.056–0.066 KLD; -2,381 MiB (29,044) |
| `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad` | `Radiance 1.17.0` (`fp8`) → `2.3.0` (`i8`, n=1) | 8K / 10.4K turn 0 | 2,739→2,751 / 2,614→2,256 | 49.1→52.4 / 81.3→72.3 | 0.0079 KLD (`1.17.0`); -13.7% turn-0 pf |

**Takeaway:** `Sly vLLM` owns speed and VRAM headroom (`1.9.1` proven at 145K, `1.14.1` cutting memory), whereas native `Radiance 1.17.0` (`IQ4R-L-V4`) owns 4-bit fidelity until `2.3.0` `i8` KV curves and KLD land.

> **FIGURE F4 (spec, not drawn yet):** November `Qwen3.8-27B` KLD ladder (0.0045 to 0.089) paired with n=1 smoke deltas (`Sly 1.14.1` -2,381 MiB VRAM; `Radiance 2.3.0` -13.7% 10.4K prefill).

---

## Which Stack to Run Today

| Use Case | Recommended Stack & Model | Key Flags & Caveats |
|---|---|---|
| **Long-context coding (100K–260K)** | `Sly 1.9.1` / `1.14.1` + `RedHatAI/Qwen3.8-27B-MXFP4` + `syvai/Qwen3.8-27B-DFlash2-W4A16` | ctx 260,000, `MAXSEQS=2`, `fp8` KV, `CACTUS_DELTA=0`, `HIP_FORCE_DEV_KERNARG=0`. Proven to 145K (`1.9.1`); `1.14.1` awaits 100K+ n >= 2; skip `1.15.1`. |
| **Fidelity-critical 27B** | Native `Radiance 1.17.0` + `StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad` | 0.0079 KLD, `fp8` KV, `--gpu-headroom-mib 596` (vs 96 default). Hold `2.3.0` (`i8`) pending n >= 2 and KLD. |
| **Zero-Docker or ≤64K GGUF** | `llama.cpp` Vulkan (`b9950`+) + `unsloth/Qwen3.6-27B-MTP-GGUF` or `unsloth/Qwen3.8-27B-GGUF` | Keep `f16` KV, `MTP`, 2,048–4,096 thinking cap (`q8_0` fails 5% rule). Skip `hipfire` and host `vLLM 0.29.0`. |

## Limits & Open Questions

- **Model split:** July (`Qwen3.6-27B`) and Sept–Nov (`Qwen3.8-27B`) answer within-era questions only (`Sly` on `Qwen3.6` and 133K coding on `Qwen3.8` never ran).
- **Nov n=1 smokes (2350/875 MHz):** `Sly 1.14.1` (-2,381 MiB) and `Radiance 2.3.0` (-13.7% prefill) are upgrade gates ahead of n >= 2 sweeps.
- **`HIP_FORCE_DEV_KERNARG=0` scope:** Proven on `Sly 1.6.0` / `7.0.0-34-generic` (3/3); `1.8.1`/`1.9.1` ran `7.0.0-38-generic` without it (0 faults 2026-10-24 to 2026-11-17).
- **Open gaps:** `Sly 1.14.1` 100K+ n >= 2, `1.9.1` 145K–262K, `1.15.1` 27B, `Radiance 2.3.0` n >= 2 / `i8` KLD, and `1.6.0` lookup-draft attribution (108–203 tok/s).

## Methodology, Hardware & Disclosures

Every number was directly measured on our R9700 unless noted as derived, a power-law fit, or a hardware spec, and maps to committed campaign logs and the repository's number ledger.

| Layer | Specification & Progression (July–November 2026) |
|---|---|
| **GPU** | Self-purchased AMD R9700 (`gfx1201`), 32,624 MiB VRAM (~31.86 GiB usable, vendor 32 GB) |
| **Host CPU / RAM** | AMD Ryzen 5 3600, 31 GB RAM (no swap July; 4.7 GiB swap by November) |
| **OS & Kernel** | Ubuntu 24.04; kernel 6.17 (July) → `7.0.0-34-generic` (2026-10-23) → `7.0.0-38-generic` (Oct–Nov) |
| **ROCm & Stack** | `ROCm 7.x` + Vulkan `b9950` (July) → `ROCm 7.13`/`10.0` (HIP 7.15, Sept) → `ROCm 10.1` (`Sly`/`Radiance`) |
| **Power / Clocks** | 210 W cap (Sept–Oct); 2350 MHz GFX / 875 MHz memory caps (Nov 27 n=1 smokes) |

Exclusive GPU mode separated cold unique prompts (8K–150K, 256 gen; 512–2,048 probes) from warm reuse, coding suites (64K, 128K, ~132.9K), blind reviews, and 12-arm KLD vs `Q8_0` (128 × 32). Quarantined `ROCM_ATTN` and voided July `vitest` runs are excluded; multi-GPU was not tested.

**Disclosure:** Self-purchased hardware by Peter Dajka (`dp-craft`), zero affiliation with AMD, `llama.cpp`, `hipfire`, `vLLM`, Sly, Radiance, or model publishers. Harnesses and conclusions are independent; LLM-assisted drafting used committed reports in [`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700), with full human editing and ownership by Peter Dajka.

## Corrections

- **2026-12-01 (July errata):** Earlier July posts crossed `unsloth` (70.3) and `Qwopus3.6-27B-v1-preview-Q4_K_M` (31.1) into 2.25× and rounded MiB-to-GiB slightly (Appendix A); only clean re-graded runs appear here.
- **2026-09-10 (`hipfire` prefill):** Superseded 182.5 tok/s (2.27×) 73K with the 5-run median 146.7 tok/s (1.82× derived); `ROCm 7.13` verdicts superseded by `ROCm 10.0`.

## Reproduce

Campaign harnesses and launchers live in [`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700) (links in Appendix B):

```bash
MODEL=<path-to-Qwen3.6-27B-MTP-Q4_K_M.gguf> BACKEND=vulkan KV=f16 MTP=1 CTX=65536 UB=2048 B=4096 bash stack/serve/llamacpp/serve_llamacpp.sh
IMAGE=ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1 PROFILE=sly-redhat/redhat-mxfp4-dflash MAXLEN=260000 MAXSEQS=2 CACTUS_DELTA=0 bash stack/serve/vllm/serve_vllm.sh start
```

---

## Appendix A — Full Depth Curves & Measurements

*All figures below come from the linked campaign `results.jsonl` and `boots.jsonl` logs unless noted as derived or single-run (`n=1`).*

### Table A1. July `llama.cpp` Vulkan `b9950` substrate (`unsloth/Qwen3.6-27B-MTP-GGUF (Q4_K_M)`, `ctx 65,536`)

| Probe | KV | MTP | `n` | Prefill (tok/s) | Decode (tok/s) | TTFT (s) | Peak VRAM / GTT (MiB) |
|---|---|---:|---:|---:|---:|---:|---|
| `pf-cr8000` (8,130–8,132 tok) | `f16` | 0 | 3 | 830.8 | 29.78 | 9.79 | — |
| `pf-cr32000` (32,263–32,265 tok) | `f16` | 0 | 3 | 756.3 | 27.79 | 42.66 | 21,484 / 469 |
| `pf-cr64000` (62,368–62,369 tok) | `f16` | 0 | 3 | 666.1 | 25.51 | 93.63 | 21,536 / — |
| `warm-cr32000` (identical tail) | `f16` | 0 | 4 | — | — | 3.12 | — |
| `pf-cr32000-q8` | `q8_0` | 0 | 3 | 666.9 (-11.8%, derived) | 28.2 | — | 19,423 / — |
| `pf-cr64000-q8` | `q8_0` | 0 | 3 | 539.0 (-19.1%, derived) | 26.3 | — | 19,765 / — |
| `pf-cr32000-mtp1` | `f16` | 1 | 3 | 716.7 (-5.2%, derived) | 55.22 (2.0×, derived) | 45.02 | 22,949 / 911 |

- **Warm cache flags & July quality forensics:** `--cache-reuse 256 --cache-ram 8192` matched warm TTFT (`42.70` cold vs `3.11` s warm). Shallow tuning (`~50–100` tokens, `n=1`, temp `0.6`) hit `100%` on `11` deterministic tasks (`512–2,048` cap, `0%` runaways vs `7.1%` uncapped `MTP`-on and `0%` uncapped `MTP`-off on `Qwopus3.6-27B-v1-preview-Q4_K_M`). Cleanly re-graded `64K`/`128K` (`n=2`) scored `68% / 75% / 79%` (`64K`) and `68% / 73% / 73%` (`128K`) at `1,024 / 2,048 / 4,096` budgets (`q8_0` dropped `-2` points to `71%` and collapsed `lru-cache` `78 → 47` on `unsloth`, `66 → 45` on `Qwopus3.6`). At `~132.9K` (`163,840` ctx, `n=15`/cell): `4,096 → 16,384` scored `78.3% → 78.6%` (`+0.3` pts, `t=0.37`, `sd 1.8`, `+59.8` s from `156.9 → 216.7` s); quants `Q4_K_M` (`78.3%`), `UD-Q4_K_XL` (`69.8%`), `Q5_K_M` (`76.5%`), and `Q6_K` (`80.9%`) fell within noise (`|t| ≤ 1.98 < 2.776`), with `Q5_K_M` `f16` peaking at `31,918` MiB VRAM + `2,841` MiB GTT (`1,551–2,841` MiB across all `14` cells). July archive MiB-to-GiB errata: `18,707–18,718` MiB = `18.3` GiB; `20,321–20,652` MiB = `19.8–20.2` GiB.

### Table A2. September depth curves & diagnostics (`Qwen3.8-27B`)

| Arm & configuration | Depth 1 | Depth 2 | Depth 3 | Depth 4 | Power-law exponent / notes |
|---|---|---|---|---|---|
| `hipfire 0.3.0-beta` default (`ROCm 10.0`, `n=5` med) | 18K: 469.0 pf / 21.9 `DFlash` | 37K: 260.5 pf / 17.8 `DFlash` | 55K: 108.7 pf / 11.7 `DFlash` | 73K: 80.5 pf / 11.4 `DFlash` | Prefill exponent -1.324, `R² 0.961` (`3.4×` slower fallback >32,768 tok) |
| `hipfire 0.3.0-beta` `flash_prefill=1` (`DFlash` active, `n=5` med) | 18K: 469.0 pf | 37K: 326 pf | 55K: 232 pf | 73K: 146.7 pf (1.82×, derived) | Prefill exponent -0.797, `R² 0.939` (`flash_prefill_min_ctx=1000000` avoids `6.7` tok/s collapse) |
| `llama.cpp` `f16` vs `q8_0` KV (18K–73K matched) | 18K: 901 / 853 pf | — | — | 73K: 594 / 424 pf | `f16` exponent -0.294 (`R² 0.992`); `q8_0` exponent -0.499 (`R² 0.989`); `18K` `1.9×`, `73K` `4.0×` vs `hipfire` |
| `vllm-radiance 0.9.3` Phase B (`RedHatAI INT4`, `auto` `BF16` KV, `ctx 114,688`, `MTP-3`, `n=3`) | 8K: 1,242.2 pf / 42.11 dec | 20K: 807.4 pf / 43.43 dec | 40K: 768.0 pf / 50.56 dec | 98K: 661.8 pf / 44.32 dec | Decode flat (exponent +0.035, `R² 0.208`); 40K crossing point; `+1.12` GiB draft |
| `llama.cpp b10909` (`UD-Q4_K_XL`, `q8_0` KV, `ctx 200K`, `MTP`, `n=3`) | 8K: 890.0 pf / 67.40 dec (`+60%`) | 20K: 882.4 pf / 57.43 dec | 40K: 804.8 pf / 49.48 dec | 98K: 636.6 pf / 35.43 dec | Decode decay (exponent -0.257, `R² 0.965`) |

- **September forensics:** `hipfire` `ROCm 7.13` coding bursts hit `150.30` vs `63.50` tok/s (`1.55` vs `3.27` s); `3K/10K` tied (`202.0` vs `199.4` s); `18K–73K` `llama.cpp + MTP` decoded `55.9 / 63.2 / 54.6 / 41.4` tok/s (`hipfire` `AR` `29.5 → 23.2`). Multi-agent `400`-char turns across `70,000`-char prompts saw `memory.cask.enabled` cost `47%` (`1.88×`) prefill on `ROCm 10`; `7/19` boots wedged in `gemm_gate_up_mq4g256v2_wmma_gfx12_bt12`. Host `vLLM 0.29.0` `512/256` hit `16.17` dec / `1,085.3` pf (`~292` s total at 32K).

### Table A3. October `Sly 1.6.0` & `1.9.1` curves, 10K reconciliation & November `n=1` smoke (`Qwen3.8-27B`)

| Campaign / arm | Depth 1 | Depth 2 | Depth 3 | Depth 4 | Notes |
|---|---|---|---|---|---|
| `Sly 1.6.0` `Quark-MXFP4` `AR` (150K, `n=2`, clean `rep 1`) | 8K: 2,845 pf / 33.8 dec | 20K: 2,574 pf (JIT `rep 0`: 1,870) | 40K: 2,291 pf (JIT `rep 0`: 1,987) | 136K: 1,500 pf / 17.9 dec | Slower-rep `p50` prefill exponent -0.206 (`R² 0.845`); `AR` decode exponent -0.227 (`R² 0.924`); `131K` turn 8 (`15,084` new on `115,648` cached) `15.06` s |
| `Sly 1.6.0` `+ DFlash2 k=7` (150K, `n=2`, 2-rep means) | 8K: 2,645 pf (`rep 0/1`: 2,502/2,788) / 136.6 dec | 20K: 2,640 pf | 40K: 2,356 pf | 136K: 1,499 pf / 100.5 dec | `30,442` MiB peak; conv `108–203` (`τ = 5.68`, `66.9%` vs `30.6–52.9%` cold; `184.8 → 108.3` s, `86%` prefill); `0` faults in `29` reqs (`150K AR` `402` s & `170K` `~156.4K` `387.3` s: `2` faults / `84` reqs; `170K` `MAXLEN 170,000`, `util 0.90`, `332,822` pool, `30,259` MiB / `29.55` GiB at `148,642` tok, `51.1%` pool, `64–120` GTT, `64.5–66.4` dec; block `64 → 880`) |
| `Sly 1.9.1` `RedHat MXFP4 DFlash2 k=7` (262K, `δ 0`, `n=2`, temp 0.2) | 10K: 3,236 pf / 100.2 dec (`91.02` & `109.32`) | 50K: 2,797 pf / 73.9 dec | 100K: 2,416 pf / 93.9 dec | 145K: 2,125 pf / 80.5 dec | `27.15 → 22.53` verify steps/s (`36.8 → 44.4` ms/step; step-rate exponent -0.068, derived, `R² 0.895`; prefill `R² 0.919`); `0` faults on `kernel 7.0.0-38-generic` |
| `Sly 1.9.1` `RedHat MXFP4` (`δ 0`, 262K, `dp-sharp`, `n=3`, temp 1.0) | 10K: 86.9 dec (`97.51`, `82.54`, `80.61`) | 50K: 96.0 dec | 100K: 82.5 dec | — | Reconciled vs `1.8.1` `δ 0.5` `froggeric-v22.5` (`122.3` at `110K`; `1.9.1` `δ 0.5` `v22.5-sly2` hit `122.72`) |
| `Sly 1.9.1` `RedHat MXFP4 MTP k=4` (262K, `δ 0`, `n=2`) | 10K: 62.8 dec | 50K: 73.7 dec | 100K: 73.0 dec | 145K: 68.0 dec | 51–54 ms/step |
| `Sly 1.9.1 → 1.14.1` (`n=1` smoke, capped clocks) | 8K cold: 3,351 → 3,382 pf (86.6 → 91.1 dec) | 10.7K conv turn (turn 0, cold): 3,262 → 3,337 pf (60.7 → 58.8 dec) | — | — | Serving VRAM 31,425 → 29,044 MiB (-2,381 MiB, derived) |
| `Radiance 1.17.0 → 2.3.0` (`IQ4R-L-V4`, `n=1`, capped clocks) | 8K cold: 2,739 → 2,751 pf (49.1 → 52.4 dec) | 10.4K conv turn (turn 0, cold): 2,614 → 2,256 pf (-13.7%, derived; 81.3 → 72.3 dec) | — | — | `2.3.0` forces `i8` KV; VRAM 32,188 → 31,872 MiB (-316 MiB, derived) |

- **October fault & Cactus forensics:** Pointer logging traced PCIe BAR reads at `0x6c94bc6a2000` with bit `44` cleared from `0x7c930da00000` (`2.4–3.0k` prefill post-fix). `1.8.1` `δ 0.5` hit `9` loops across `777/1,067` windows; `1.9.1` `δ 0.5` emitted `491,925` vs `120,001` tokens (`239,521` across `7` loops).
- **November `n=1` cross-engine deltas (`Sly 1.14.1` vs `Radiance 2.3.0`):** `Sly` led `8K` decode (`+73.8%`, `91.1 vs 52.4`) and trailed `~10.5K` turn-0 decode (`-18.7%`, `58.8 vs 72.3`).

---

## Appendix B — Verified Launch Configurations & Commit Pins

**Committed campaigns & findings referenced in this essay:**

- **July `llama.cpp b9950`:** [`2026-07-13-0733-27b-serving-substrate`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-07-13-0733-27b-serving-substrate) · [`2026-07-13-1657-27b-quality-at-depth`](https://github.com/dp-craft/r9700/tree/main/campaigns/quality/2026-07-13-1657-27b-quality-at-depth) · [`2026-07-14-0000-hardest-tasks-27b-vs-35b`](https://github.com/dp-craft/r9700/tree/main/campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b)
- **September (`hipfire`, `vLLM 0.29.0`, `vllm-radiance 0.9.3`):** [`2026-09-10-0100-hipfire-engine-evaluation`](https://github.com/dp-craft/r9700/tree/main/campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation) · [`2026-09-11-2047-vllm-qwen38-27b-int4`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-09-11-2047-vllm-qwen38-27b-int4) · [`2026-09-12-1844-vllm-window-budgets`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-09-12-1844-vllm-window-budgets)
- **October (`Sly 1.6.0`–`1.9.1`, kernarg, Cactus):** [`2026-10-22-1406-vllm-sly-mxfp4-dflash`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash) · [`2026-10-22-1506-vllm-sly-mxfp4-dflash-170k`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-22-1506-vllm-sly-mxfp4-dflash-170k) · [`2026-10-23-0023-vllm-gpu-fault-solved-hip-kernarg`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-23-0023-vllm-gpu-fault-solved-hip-kernarg.md) · [`2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth) · [`2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops`](https://github.com/dp-craft/r9700/blob/main/docs/findings/agentic/2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops.md)
- **November (KLD & `n=1` smoke):** [`2026-11-09-1825-27b-arms-kld`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-09-1825-27b-arms-kld) · [`2026-11-27-1417-sly-radiance-upgrade-27b-inkling`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling)

**`Sly vLLM` (`sly-redhat/redhat-mxfp4-dflash` + `sly-official/_engine.env`, `RedHatAI/Qwen3.8-27B-MXFP4` rev `16a86728`, pinned `1.9.1-rocm10.1` or `1.14.1-rocm10.1`; earlier stages used `llama.cpp` `961e4b26a` / `6fdd0ac` and `hipfire` `800ddf7`, plus July sibling quants `UD-Q4_K_XL`, `Q5_K_M`, `Q6_K`, `Q4_K_S`):**

- **Host wrapper variables & settings-file split:** `sly-official/_engine.env` maps `RADIANCE_CACTUS_DELTA=${CACTUS_DELTA:-0}`, so operators pass `CACTUS_DELTA=0` in the host environment (exported automatically by `start_redhat_27b.sh`; default 0 since `2026-11-28`, whereas October runs explicitly passed `CACTUS_DELTA=0` against the 0.5 image default). `start_redhat_27b.sh` reads `CLAUDE_CODE_MAX_CONTEXT_TOKENS` (`MAXLEN`), `PORT`, and served name from the host `settings-redhat.json` file; `serve_vllm.sh` runs standalone without that file when given explicit `PROFILE`, `MAXLEN`, `MAXSEQS`, and `CACTUS_DELTA=0` (`bash stack/serve/vllm/start_redhat_27b.sh serve`).
- **October vs November context/concurrency split:** October `2026-10-30` `δ 0` depth sweeps and blind-review runs used `--max-model-len 262000 --max-num-seqs 1` without `HIP_FORCE_DEV_KERNARG=0` (`kernel 7.0.0-38-generic`; earlier `2026-10-30` `δ 0.5` depth sweeps used `110000`); from `2026-11-09`/`2026-11-10` (`27b.conf`) and `2026-11-17` (`sly-official/_engine.env`), production and November `1.14.1` smoke runs use `--max-model-len 260000 --max-num-seqs 2` with `HIP_FORCE_DEV_KERNARG=0` restored defensively (`ctx 200,000` on September `llama.cpp b10909`).
- **Container environment:** `HIP_FORCE_DEV_KERNARG=0`, `HIP_VISIBLE_DEVICES=0`, `GPU_MAX_HW_QUEUES=1`, `RADIANCE_CACTUS_DELTA=0`, `RADIANCE_MXFP4=1`, `RADIANCE_MXFP4_W4A8=1`, `RADIANCE_MXFP4_W4A8_MIN_M=0`, `RADIANCE_MXFP4_DECODE_MAX_M=128`, `RADIANCE_MXFP4_SANITIZE=0`, `RADIANCE_MXFP4_A_TILED_MIN_M=513`, `RADIANCE_MXFP4_WPERM=1`, `RADIANCE_MXFP4_WIDE_MAX_M=192`, `RADIANCE_ADAPTIVE_WIDTH=perseq`, `RADIANCE_KV_GROUP_SIZE=8`, `RADIANCE_FUSED_NORM_QUANT=1`, `RADIANCE_LMHEAD_FP8=1`, `RADIANCE_LMHEAD_INT4=1`, `RADIANCE_EMBED_INT8=1`, `RADIANCE_EMBED_BITS=4`.
- **Engine & speculative flags:** `--max-model-len 260000 --max-num-seqs 2 --gpu-memory-utilization 0.93 --kv-cache-dtype fp8 --mamba-ssm-cache-dtype bfloat16 --attention-backend R4D_HYBRID --max-num-batched-tokens 4096 --compilation-config.cudagraph_mode FULL_DECODE_ONLY --compilation-config.cudagraph_capture_sizes '[8,16,24,32,40,48,56,64]' --enable-prefix-caching --no-async-scheduling --speculative-config.method dflash --speculative-config.model /draft --speculative-config.num_speculative_tokens 7 --speculative-config.draft_sample_method probabilistic --speculative-config.attention_backend TRITON_ATTN`.

**Native `Radiance` (`StillDeadcode/qwen3.8-27b-iq4r-l-v4.rad`):**

- **`1.17.0` CLI flags:** `--tp 1 --max-model-len 260000 --kv-cache-dtype fp8 --max-num-seqs 2 --gpu-headroom-mib 596 --reasoning-effort-map high=xhigh` (with `HIP_FORCE_DEV_KERNARG=0`).
- **`2.3.0` `--config` mode:** `serve_radiance.sh` passes the same parameters with `--kv-cache-dtype i8` (`2.x` refuses CLI flags and `fp8` KV on 27B) through a temporary flag-to-YAML translation inside the container and mounts the generated YAML read-only as `--config /config/radiance.yaml`.

---

## Appendix C — Glossary

- **`AR` (Autoregressive decode):** Standard token-by-token generation with speculative decoding disabled (`MTP=0` / no drafter), limited on a single stream by weight- and KV-read memory bandwidth.
- **Cactus `δ` (host `CACTUS_DELTA` → container `RADIANCE_CACTUS_DELTA`):** Speculative rejection tolerance above exact token matching; `CACTUS_DELTA=0` (`RADIANCE_CACTUS_DELTA=0` inside the container) preserves exact target distribution (stock sampling), while `δ 0.5` raises draft acceptance at the risk of repetitive token lock-in.
- **`Claude Code` (`claude -p`):** Anthropic's CLI coding agent used in headless mode (`claude -p`) to drive real multi-turn tool-use and code-review sessions.
- **`DFlash` vs `DFlash2`:** Block-parallel speculative draft architectures; `hipfire` tested a 5-layer `DFlash` draft head, while `Sly vLLM` and native `Radiance` run the `DFlash2` (`k=7`) drafter (`syvai/Qwen3.8-27B-DFlash2-W4A16` or merged into `.rad`) proposing 7 draft tokens per verify step.
- **`--gpu-headroom-mib`:** Native `Radiance` flag reserving N MiB of VRAM unclaimed so a shared desktop compositor does not run out of memory (596 MiB in our 27B launchers vs the 96 MiB default).
- **GTT (Graphics Translation Table):** Host system RAM mapped for GPU use over PCIe when allocations exceed 32,624 MiB physical VRAM (4.7 GiB swap or system memory spills degrade speed severely during active overflow).
- **`HIP_FORCE_DEV_KERNARG=0`:** ROCm environment toggle forcing HIP kernel launch arguments into host memory rather than GPU device memory over PCIe BAR, avoiding bit-44 memory-fault corruption on `gfx1201`.
- **KLD (KL divergence):** Information-theoretic distance between a quantized checkpoint's next-token probability distribution and a `Q8_0` baseline (0.0 = identical probabilities; lower is closer to reference).
- **KV cache precision (`f16` / `q8_0` / `fp8` / `i8`):** Numerical format of stored key-value attention states across context turns.
- **MTP (Multi-Token Prediction):** Native speculative head bundled inside `Qwen3.6`/`Qwen3.8` weights predicting upcoming tokens alongside the main forward pass.
- **TTFT (Time To First Token):** Wall-clock latency from request submission to the first generated output token, dominated by cold prompt prefill or warm prefix-cache lookup.
- **`τ` (Mean accept length):** Average tokens emitted per speculative verify step (`1 + accepted / drafts` on `Sly` and `Radiance`, up to `k + 1` tokens per step).
- **`W4A8` vs `W4A16`:** Weight and activation numeric precisions; `W4A8` multiplies 4-bit weights against 8-bit (`fp8`) activations on RDNA4 matrix cores (`MXFP4` on `Sly`), whereas `W4A16` dequantizes 4-bit weights to 16-bit (`bf16`/`fp16`) activations (used by host `vLLM` / `vllm-radiance` `INT4`).
