<!-- article
id: S5.4
version: 2
updated: 2026-12-02
published: none
skeleton: docs/analysis/series-s5-vllm-radiance.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# One vLLM Flag Took a 35B-A3B MXFP4 MoE from 16.6 to 110.2 tok/s on One AMD R9700

**Why Default EMULATION Stalled at ~16 tok/s, What --moe-backend triton_unfused Changes, and Where It Loses**

*Peter Dajka · 2026-12-02 · independent, self-purchased hardware*

On one 32 GB AMD Radeon AI PRO R9700 (640 GB/s press-listed bandwidth, 210 W cap), `amd/Qwen3.5-35B-A3B-MXFP4` (~3B active parameters, routing 8 of 256 experts per layer) stalled at 16.6 tok/s decode at 10k context, 15.4 at 50k, and 15.8 at 100k under Sly vLLM 1.9.1 (vLLM 0.32.0) with a DFlash drafter at concurrency 1 — about 15 seconds to generate 256 tokens at 10k.

Reading vLLM's MXFP4 selector in the image explained why decode stayed flat across a near-tenfold context jump. Native MXFP4 MoE kernels reject RDNA4 (`gfx1201`), so vLLM picks `EMULATION`, dequantizing all 256 experts across all 40 layers to BF16 every forward pass (~96 GB of traffic per step).

Adding `--moe-backend triton_unfused` lifts DFlash decode at concurrency 1 to 110.2 tok/s at 10k (6.6×, derived from unrounded means), 92.9 at 50k (6.0×), and 67.3 at 100k (4.2×), cutting 10k generation to about 2.3 seconds. Trade-offs: prefill slows 13.7–21.5%, activations fall back to BF16, and the single sanity prompt hit its 300-token cap mid-thought, so output parity is not yet verified.

| Model & Drafter | Runtime & MoE Backend | Context (tokens) | Decode (tok/s) | Prefill (tok/s) | TTFT (s) | Total (s) | Step Time (derived) | Row Label |
|---|---|---|---:|---:|---:|---:|---:|---|
| `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` | Sly 1.9.1 · `EMULATION` | 10k (10,157–10,159) | 16.6 | 5,739 | 1.77 | 17.1 | ~173 ms | `dflash-k7-10000` |
| `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` | Sly 1.9.1 · `triton_unfused` | 10k (10,157–10,159) | **110.2** (6.6×) | 4,946 (−13.8%) | 2.05 | 4.4 (3.9×) | ~27 ms | `dflash-unfused-10000` |
| `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` | Sly 1.9.1 · `EMULATION` | 50k (49,324–49,327) | 15.4 | 4,740 | 10.41 | 27.1 | ~187 ms | `dflash-k7-50000` |
| `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` | Sly 1.9.1 · `triton_unfused` | 50k (49,324–49,327) | **92.9** (6.0×) | 3,721 (−21.5%) | 13.25 | 16.1 (1.7×) | ~32 ms | `dflash-unfused-50000` |
| `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` | Sly 1.9.1 · `EMULATION` | 100k (97,950–97,953) | 15.8 | 3,679 | 26.63 | 43.1 | ~182 ms | `dflash-k7-100000` |
| `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` | Sly 1.9.1 · `triton_unfused` | 100k (97,950–97,953) | **67.3** (4.2×) | 3,175 (−13.7%) | 30.85 | 34.7 (1.2×) | ~44 ms | `dflash-unfused-100000` |

*Means of 3 sequential cold requests per depth (concurrency 1, 256 generated tokens, temp 1.0, thinking on, fp8 KV, 262,000 window, 7 draft tokens, lossless Cactus δ 0, 210 W cap). Derived step times divide run-wide tokens/step (2.88 vs 2.95) by mean decode. Boot KV pool: 305,666 vs 448,702 tokens; peak VRAM: 31,597 vs 31,327 MiB of 32,624. Unrounded means govern ratios (100k: 67.273 ÷ 15.840 = 4.247 → 4.2×, vs 67.3 ÷ 15.8 = 4.26).*

## Decode Jumped 6.6× at 10k and 4.2× at 100k

`EMULATION` held flat at 15.4–16.6 tok/s from 10k to 100k, confirming a fixed per-step bottleneck independent of KV depth. Switching to `--moe-backend triton_unfused` lifted decode to 110.2, 92.9, and 67.3 tok/s (6.6×, 6.0×, and 4.2×), narrowing as context grows.

At 10k, derived step time fell about 6.5× (~173 to ~27 ms) while draft acceptance barely moved (2.88 vs 2.95 tokens/step). Two cells show wide spread — 110.97, 91.39, 76.31 tok/s at 50k `triton_unfused` and 19.22, 14.22, 14.08 at 100k `EMULATION` — and two rose from request 0 to 2 (Appendix A), likely from temperature 1.0 sampling variance since per-request acceptance was not logged.

Three non-DFlash runs (plain decode on both backends plus built-in MTP) logged `Capturing CUDA graphs (FULL): 0it` and ran ungraphed, where launch overhead masked backend cost and briefly misled us. We exclude them; why DFlash captured graphs is open (candidate: `cudagraph_capture_sizes` starts at 8 tokens, matching a 1 + 7 verify step).

![Paired horizontal bar chart, three rows for 10k, 50k and 100k tokens of context. Default backend (EMULATION) decode bars at 16.6, 15.4 and 15.8 tokens per second; triton_unfused bars at 110.2, 92.9 and 67.3, marked 6.6×, 6.0× and 4.2× faster. A second panel shows prefill falling from 5,739 to 4,946, 4,740 to 3,721 and 3,679 to 3,175 tokens per second, marked −13.8%, −21.5% and −13.7%.](img/F1.svg)

> **Figure F1.** Mean decode (left, with request dots) and prefill (right; spread in Appendix A), DFlash drafter, concurrency 1. Ratios derive from unrounded means; three depths only, no curve fit.

## Prefill Slowed at Every Depth, Moving Break-Even to 7–88 Tokens

Prefill dropped across every depth, raising TTFT from 1.77 to 2.05 s at 10k (+0.28 s), 10.41 to 13.25 s at 50k (+2.85 s), and 26.63 to 30.85 s at 100k (+4.22 s). Tight per-request values rule out noise; why 50k fell sharpest (−21.5% vs −13.8% and −13.7%) is unprofiled, though extra unfused kernel launches are one candidate.

On 256-token cold requests, slower prompt ingestion shrinks whole-request speedups from 3.9× at 10k (17.1 vs 4.4 s) to 1.7× at 50k (27.1 vs 16.1 s) and 1.2× at 100k (43.1 vs 34.7 s), where reading the prompt dominates.

![Stacked horizontal bars, six rows (two backends at three depths), each split into prompt time and generation time. Totals: 17.1 vs 4.4 seconds at 10k, 27.1 vs 16.1 at 50k, 43.1 vs 34.7 at 100k. Under each triton_unfused bar, the extra prompt time with the flag: +0.28, +2.85 and +4.22 seconds.](img/F2.svg)

> **Figure F2.** Cold-request total split into TTFT and derived generation (tokens 2–256, lighter shade; phase colours), means of 3. Extra prompt time (+0.28, +2.85, +4.22 s) sits beneath each flag bar; total time falls 3.9× at 10k vs 1.2× at 100k.

Because the flag adds upfront TTFT while saving about 51, 54, and 48 ms per generated token after the first, total cold-request time breaks even past roughly 7 tokens at 10k, 53 at 50k, and 88 at 100k (1 + extra TTFT ÷ saving per token, assuming constant decode).

![Three line charts of request time against reply length from 1 to 256 tokens. In each, the default backend starts lower and rises steeply; triton_unfused starts higher and rises slowly. The lines cross at about 7 tokens at 10k, 53 at 50k and 88 at 100k. Measured 256-token totals: 17.1 and 4.4 seconds at 10k, 27.1 and 16.1 at 50k, 43.1 and 34.7 at 100k.](img/F3.svg)

> **Figure F3.** Estimated cold-request time over 1–256 tokens (TTFT + (reply − 1) ÷ decode, dashed lines on separate panel scales; footer formula) vs measured 256-token mean totals (dots, slightly higher from per-request averaging). Crossings sit near 7, 53, and 88 tokens.

## KV Capacity Grew by Nearly Half with Over 1 GiB VRAM Free

At boot, `triton_unfused` allocated 448,702 KV tokens vs 305,666 for `EMULATION` (+47% derived; 1.71 vs 1.17 full 262,000 windows — Qwen3.5's hybrid attention/SSM layout packs ~143k extra tokens into ~1.5 GiB). One untested candidate is that `EMULATION`'s ~1.6 GB/layer transient BF16 buffer lowers memory left after vLLM's profiling pass.

| MoE Backend | Boot KV Pool (tokens) | 262,000 Windows | Peak VRAM (MiB) | Free VRAM at Peak (MiB, derived) | Peak GTT (MiB) |
|---|---:|---:|---:|---:|---:|
| `EMULATION` | 305,666 | 1.17 | 31,597 | 1,027 | 279 |
| `triton_unfused` | 448,702 | 1.71 | 31,327 | 1,297 | 180 |

At least 1,027 MiB of 32,624 stayed free (1 s sampling) with zero faults. Peak GTT (279 and 180 MiB) exceeded the 48 MiB of a same-day 27B run with Chrome and PyCharm closed (open desktop untraced). Boot times (168 s and 399 s) are omitted from the main table because they include unrecorded persistent compile-cache misses.

## Why It Happens: EMULATION Expands All 256 Experts Every Step

Reading Sly 1.9.1 (vLLM 0.32.0, not diffed upstream) showed why this checkpoint stalls. Sly's custom W4A8 kernels accelerate dense layers only; MoE layers enter `oracle/mxfp4.py`, which ranks MXFP4-activation backends ahead of BF16-activation ones. Native MXFP4 kernels (`AITER` for `gfx950`, `CUTLASS` for CUDA) reject `gfx1201`, so `EMULATION` wins auto-selection (`Using 'EMULATION' Mxfp4 MoE backend` / `This will dequantize weights on the fly`).

Every forward pass across all 40 layers, `EMULATION` dequantizes all 256 experts to BF16 one layer at a time, runs Triton fused-MoE, and discards the buffer. From `config.json` (hidden size 2048, expert width 512, 3 matrices per expert — gate, up, down — 256 experts, 40 layers):

| Item per Forward Pass (derived unless noted) | Estimate |
|---|---:|
| BF16 bytes written by dequantization, 40 layers (1.61 GB/layer) | 64.4 GB |
| Packed 4-bit weights and scales read | ~17.1 GB |
| BF16 expert bytes read by GEMM: 8 verify tokens (1 + 7) touch ~57 of 256 experts/layer (22%) if independent | ~14.5 GB |
| **Total memory traffic per forward pass** | **~96 GB** |
| Floor at 640 GB/s press-listed memory bandwidth, 100% efficiency | ~150 ms |
| Derived 10k step time (2.88 ÷ 16.6) | ~173 ms |

(Recomputing 57.4 ÷ 256 × 64.4 GB gives 14.4 GB vs ~14.5 GB from rounding, leaving ~96 GB unchanged.) Sitting just below the ~173 ms step (~23 ms overhead, near `triton_unfused`'s ~27 ms step) matches a bandwidth floor, explaining flat decode (15.4–16.6 tok/s) and fast amortized prefill.

![Paired horizontal bars, three rows for 10k, 50k and 100k. Default backend steps of about 173, 187 and 182 milliseconds, with a line at 150 across all rows marking the estimated expansion floor; triton_unfused steps of about 27, 32 and 44 milliseconds.](img/F4.svg)

> **Figure F4.** Estimated decode step time (run-wide tokens/step ÷ mean decode) vs the ~150 ms full-efficiency 640 GB/s expansion floor at every depth (analytical estimate, not a profile).

Setting `--moe-backend triton_unfused` passes RDNA's device gate and accepts `SiLU`, though not MXFP4 activations (`Falling back to 'TRITON_UNFUSED' with BF16 activations`). By code inspection, it dequantizes only routed experts, exposing depth-dependent KV work (~27 ms at 10k vs ~44 ms at 100k) and beating our initial diagnosis prediction of 40–60 ms steps and 40–80 tok/s decode.

## When a Different 35B Stack Reached ~200 tok/s (and Corrected Our Verdict)

Our ~200 tok/s goal was a stopping target (roughly double a dense 27B baseline omitted due to cross-report conflicts), not a card ceiling. On 2026-11-04, an early deep-dive projected 110–170 tok/s and a follow-up report saw no 35B candidate near ~200 tok/s — also miscalculating Qwen's 10k step as 37 ms instead of ~27 ms (where 200 tok/s needs ~5.4 tokens/step vs 2.95 measured; we stopped tuning Qwen there).

Later on 2026-11-04, `keptn/ornith-1.5-35b-a3b-w4a8` on native Radiance 1.16.0 (built-in 3-token MTP, same R9700, 210 W cap, same probe) reached **219.8, 205.0, and 174.5 tok/s** decode and **13,059, 8,029, and 5,301 tok/s** prefill at 10k, 50k, and 100k (derived client-clock rates, Appendix A). That cleared ~200 tok/s at 10k and 50k and prompted a dated correction in our follow-up report. It does **not** prove Radiance beats vLLM: model, engine, weights, activations, and drafter all changed together, and Ornith's coding quality is untested.

![Ornith-1.5-35B-A3B w4a8 on native Radiance 1.16.0: dot plot of nine requests at 10k, 50k and 100k tokens of context, on an axis from 140 to 240, with mean ticks at 219.8, 205.0 and 174.5 tokens per second and a line at the 200 tokens-per-second target.](img/F5.svg)

> **Figure F5.** `keptn/ornith-1.5-35b-a3b-w4a8` on native Radiance 1.16.0 (3-token MTP): requests and means of 3 (derived client-clock rates, Appendix A). Axis runs 140–240 tok/s (unlike Figure F1); line marks the ~200 tok/s target, not a card limit. Model, engine, weights, activations, and drafter all differ from Figure F1.

## Where the Flag Loses — and What to Run

- **Short replies and cold prefill:** TTFT rises (1.77 → 2.05 s at 10k; 26.63 → 30.85 s at 100k), losing on total time below ~7, ~53, or ~88 tokens and yielding only 1.2× at 100k for 256 tokens (43.1 → 34.7 s).
- **Unverified BF16 activations:** The single sanity prompt ("What is 17*23?" and reversing a string) reached 391 and `s[::-1]` before hitting its 300-token cap mid-thought with no final answer.
- **MTP incompatibility and no vendor endorsement:** Untested on Qwen here, and failed across three boots on `Ornith 1.5 MXFP4` (`not supported for unquantized MoE` on `triton_unfused`; `triton` rejects `SiLU`; `aiter` rejects ROCm RDNA4; upstream comments `"TRITON_UNFUSED has bug with MTP support"` on non-ROCm paths). Neither AMD nor vLLM recommends it (only a `Capicua25x` card does), so our launcher keeps `EMULATION` by default.

**Practical recommendation** (32 GB RDNA4 running `amd/Qwen3.5-35B-A3B-MXFP4` on Sly 1.9.1 / vLLM 0.32.0, 10k–100k, concurrency 1):

1. **Grep the boot log:** `Using 'EMULATION' Mxfp4 MoE backend` and `This will dequantize weights on the fly` confirm full-expert expansion.
2. **Set `--moe-backend triton_unfused` for DFlash replies over ~90 tokens:** Confirm `Falling back to 'TRITON_UNFUSED' with BF16 activations`; expect 110.2 vs 16.6 tok/s at 10k (67.3 vs 15.8 at 100k), larger KV capacity, and slower prefill (losing below ~7 / ~53 / ~88 tokens). **Without DFlash,** include 1 in `cudagraph_capture_sizes` (do not start at 8 or `Capturing CUDA graphs (FULL): 0it` runs ungraphed), and do not expect 110.2 tok/s.
3. **Run greedy token-agreement checks before production** against `EMULATION` on your own prompts.
4. **Measure concurrency > 1 directly;** batching shares `EMULATION`'s fixed expansion cost across users while prefill penalties remain.
5. **Do not expect ~200 tok/s on this vLLM stack as tested** (best measured: 110.2 tok/s at 10k). Only `Ornith 1.5 w4a8` on Radiance 1.16.0 reached that range here (219.8 / 205.0 / 174.5 tok/s, quality untested); raise `--gpu-headroom-mib` above its 96 MiB default (113 MiB free at peak before Chrome/GNOME Shell crashed; higher headroom is unmeasured and trims KV).

## Limits & Open Questions

- **Correctness unverified (300-token cap mid-thought).** *Impact:* speed-only until greedy parity or coding suites run vs `EMULATION`.
- **DFlash-only (8 tokens/step; no-drafter/MTP ungraphed at `0it`).** *Impact:* single-token speedup is unmeasured here (`Capicua25x` claims 92.5 DFlash vs 60.5 plain on two cards, Appendix C).
- **Concurrency 1.** *Impact:* batching narrows the decode gap; measure target load.
- **Three depths only (10k, 50k, 100k).** *Impact:* four depths are required to fit a curve, so nothing is projected toward 200k-token sessions (`triton_unfused` drops 110.2 → 67.3).
- **Cold unique prompts, 256-token replies.** *Impact:* prefix-cached turns amortize prefill over new tokens only; longer replies approach the decode ratio vs 1.2–3.9×.
- **Three requests/depth, one boot, shared desktop, one model/build/GPU.** *Impact:* temp 1.0 spread remains in two cells (Appendix A); at least 1,027 MiB stayed free with zero GPU faults while GTT (279 / 180 vs 48 MiB closed-desktop 27B) is untraced; check logs on other checkpoints or builds.

## Methodology, Hardware & Disclosures

Every number was directly measured on our R9700 unless noted in plain English as derived, estimated, or press-listed/vendor-claimed, and maps to committed campaign logs and the repository's number ledger.

| Layer | Specification |
|---|---|
| **GPU & Host** | Self-purchased AMD Radeon AI PRO R9700 (`gfx1201`), 32,624 MiB VRAM (32 GB class), 210 W cap (vs 300 W default), Ubuntu 24.04, kernel 7.0.0-38-generic, ROCm 10.1, `powersave`, PCIe 8 GT/s x16 |
| **Engine** | `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (`sha256:9744caf31e96…`, vLLM 0.32.0), `--max-model-len 262000`, `--gpu-memory-utilization 0.93`, `fp8` KV, `HIP_FORCE_DEV_KERNARG` unset (0 faults; workaround forthcoming) |
| **Models & Probe** | `amd/Qwen3.5-35B-A3B-MXFP4@2e19c657` + `z-lab/Qwen3.5-35B-A3B-DFlash@52cb554b` (6-layer drafter, 7 draft tokens, Cactus δ 0), chat template, thinking on, temp 1.0, 256 gen tokens, concurrency 1 |

One boot per backend, one warm-up before 10k, 3 cold sequential requests/depth (0 cached tokens), 1 s VRAM/GTT sampling, and client-clock definitions (`TTFT`, `Prefill = prompt ÷ TTFT`, `Decode = (generated − 1) ÷ (total − TTFT)`); draft length 7 (from 27B profile), 210 W cap, governor, and PCIe stayed fixed, and three ungraphed runs (`Capturing CUDA graphs (FULL): 0it`) were excluded.

**Disclosure:** Self-purchased hardware by Peter Dajka (`dp-craft`), zero affiliation with AMD, vLLM, Sly, or model publishers. Independent harnesses, analysis, and conclusions; LLM-assisted drafting used committed reports in [dp-craft/r9700](https://github.com/dp-craft/r9700), with full human verification, editing, and ownership by Peter Dajka.

## Corrections

None yet.

## Reproduce

Public repo: [dp-craft/r9700](https://github.com/dp-craft/r9700). Campaign [`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly) holds `results/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-k7/results.jsonl` and `.../dflash-unfused/results.jsonl`; Appendices A–B list every request and exact commands/flags. Measurement rules and `HIP_FORCE_DEV_KERNARG` are covered in forthcoming articles.

---

## Appendix A — every request

The two vLLM runs: all `MEASURED`. Client-side clock; decode = (256 − 1) ÷ (total − TTFT); prefill = prompt tokens ÷
TTFT. Request 0 at 10k is the first timed request after the warm-up.

<!-- ledger: 103 -->
| Row label | Request | Prompt tokens | TTFT (s) | Total (s) | Prefill (tok/s) | Decode (tok/s) |
|---|---:|---:|---:|---:|---:|---:|
| `dflash-k7-10000` | 0 | 10,158 | 1.7717 | 18.141 | 5,733.6 | 15.58 |
| `dflash-k7-10000` | 1 | 10,159 | 1.7689 | 16.706 | 5,743.0 | 17.07 |
| `dflash-k7-10000` | 2 | 10,159 | 1.7696 | 16.526 | 5,740.9 | 17.28 |
| `dflash-k7-50000` | 0 | 49,324 | 10.3398 | 25.823 | 4,770.3 | 16.47 |
| `dflash-k7-50000` | 1 | 49,324 | 10.3982 | 28.445 | 4,743.5 | 14.13 |
| `dflash-k7-50000` | 2 | 49,327 | 10.4788 | 26.918 | 4,707.3 | 15.51 |
| `dflash-k7-100000` | 0 | 97,952 | 26.6867 | 39.954 | 3,670.4 | 19.22 |
| `dflash-k7-100000` | 1 | 97,953 | 26.717 | 44.653 | 3,666.3 | 14.22 |
| `dflash-k7-100000` | 2 | 97,953 | 26.4825 | 44.588 | 3,698.8 | 14.08 |
| `dflash-unfused-10000` | 0 | 10,159 | 2.0469 | 4.288 | 4,963.1 | 113.78 |
| `dflash-unfused-10000` | 1 | 10,158 | 2.0584 | 4.459 | 4,934.9 | 106.21 |
| `dflash-unfused-10000` | 2 | 10,157 | 2.056 | 4.363 | 4,940.2 | 110.51 |
| `dflash-unfused-50000` | 0 | 49,325 | 13.205 | 15.503 | 3,735.3 | 110.97 |
| `dflash-unfused-50000` | 1 | 49,325 | 13.2668 | 16.057 | 3,717.9 | 91.39 |
| `dflash-unfused-50000` | 2 | 49,326 | 13.292 | 16.634 | 3,710.9 | 76.31 |
| `dflash-unfused-100000` | 0 | 97,953 | 30.793 | 34.963 | 3,181.0 | 61.15 |
| `dflash-unfused-100000` | 1 | 97,952 | 30.9506 | 34.583 | 3,164.8 | 70.19 |
| `dflash-unfused-100000` | 2 | 97,950 | 30.7965 | 34.415 | 3,180.6 | 70.48 |

Means of these rows give the key table: decode 16.6 / 15.4 / 15.8 and 110.2 / 92.9 / 67.3 tok/s. The files also hold
one summary row per depth with medians; this article quotes means of the request rows throughout.

Server counters over each whole run (`MEASURED`): `EMULATION` 807 draft steps, 5,649 drafted tokens, 1,518 accepted
(26.9%; 1 + 1,518 ÷ 807 = 2.88 tokens per step, `INFERRED`); `triton_unfused` 888 draft steps, 6,216 drafted, 1,734 accepted (27.9%; 1 + 1,734 ÷ 888 = 2.95 tokens per step, `INFERRED`), 482,494 prompt tokens, 0 cached.
The `triton_unfused` counters include the 300-token sanity prompt.

**The Ornith run** (the correction section; run `2026-11-04-1730-ornith15-w4a8-radiance` of the same campaign). Prompt
tokens, TTFT and total are `MEASURED`; the two rate columns are `INFERRED`, computed by us from them with the same
client-clock definitions as above. Every request generated 256 tokens.

<!-- ledger: R24 -->
| Row label | Request | Prompt tokens | TTFT (s) | Total (s) | Prefill (tok/s, `INFERRED`) | Decode (tok/s, `INFERRED`) |
|---|---:|---:|---:|---:|---:|---:|
| `ornith15-w4a8-10000` | 0 | 10,158 | 0.775 | 1.912 | 13,107.1 | 224.27 |
| `ornith15-w4a8-10000` | 1 | 10,158 | 0.7788 | 1.906 | 13,043.1 | 226.22 |
| `ornith15-w4a8-10000` | 2 | 10,158 | 0.7797 | 2.001 | 13,028.1 | 208.79 |
| `ornith15-w4a8-50000` | 0 | 49,328 | 6.2782 | 7.472 | 7,857.0 | 213.60 |
| `ornith15-w4a8-50000` | 1 | 49,327 | 6.0287 | 7.291 | 8,182.0 | 202.01 |
| `ornith15-w4a8-50000` | 2 | 49,326 | 6.1283 | 7.408 | 8,048.9 | 199.27 |
| `ornith15-w4a8-100000` | 0 | 97,952 | 18.4916 | 19.817 | 5,297.1 | 192.39 |
| `ornith15-w4a8-100000` | 1 | 97,950 | 18.4511 | 20.067 | 5,308.6 | 157.81 |
| `ornith15-w4a8-100000` | 2 | 97,949 | 18.4936 | 19.964 | 5,296.4 | 173.42 |

Means of these rows give the figures in the correction section: decode 219.8 / 205.0 / 174.5 and prefill 13,059 /
8,029 / 5,301 tok/s.

## Appendix B — configuration and commands

**Launcher.** Both runs went through the repository's `stack/serve/vllm/serve_vllm.sh` with profile
`sly-amd/qwen35-35b-a3b-mxfp4-dflash`:

```bash
env PROFILE=sly-amd/qwen35-35b-a3b-mxfp4-dflash PORT=8010 MAXLEN=262000 MAXSEQS=1 KV_DTYPE=fp8 \
    WATCHDOG_MIB=32 GPU_UTIL=0.93 CACTUS_DELTA=0 WAIT=1200 \
    stack/serve/vllm/serve_vllm.sh start
# second run, identical plus:
#   EXTRA_ARGS="--moe-backend triton_unfused"
```

**What the launcher ran** (as recorded in each run's command line on 2026-11-04; the committed profile has since
added `HIP_FORCE_DEV_KERNARG=0`, on 2026-11-17). Neither run set `HIP_FORCE_DEV_KERNARG` or
`HSA_OVERRIDE_GFX_VERSION`. The two command lines are identical except for `--moe-backend triton_unfused` at the end
of the second.

- Container: `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` @
  `sha256:9744caf31e9638ec11c01b6bd6e9e61198020a8d7fb80701710caa955cf9abc8`; model and drafter mounted read-only from
  pinned snapshots (revisions `2e19c6576db9…` and `52cb554b4995…`); the model's own `chat_template.jinja` mounted as
  the chat template.
- Engine: `--max-model-len 262000`, `--max-num-seqs 1`, `--gpu-memory-utilization 0.93`, `--kv-cache-dtype fp8`,
  `--mamba-ssm-cache-dtype bfloat16`, `--attention-backend R4D_HYBRID`, `--max-num-batched-tokens 4096`,
  `--compilation-config.cudagraph_mode FULL_DECODE_ONLY`, `--compilation-config.cudagraph_capture_sizes
  [8,16,24,32,40,48,56,64]`, `--enable-prefix-caching`, `--no-async-scheduling`, `--reasoning-parser qwen3`,
  `--tool-call-parser qwen3_xml`, `--default-chat-template-kwargs {"enable_thinking": true}`, server sampling
  defaults temperature 1.0, top-p 0.95, top-k 20, min-p 0.0, presence penalty 0.0. Also set: `--skip-mm-profiling`
  (by its name it changes vLLM's memory-profiling pass, on which the KV-pool hypothesis in Results rests; both runs
  set it, so it does not separate them), `--enable-mm-embeds`, `--limit-mm-per-prompt.image 0`,
  `--limit-mm-per-prompt.video 0`, `--enable-auto-tool-choice`, `--enable-force-include-usage`,
  `--enable-prompt-tokens-details`.
- Container runtime: `--shm-size 16g`; three persistent compile caches mounted from the host (one each for `/root/.cache`,
  `/root/.triton` and `/root/.aiter`, kept per image version) with `TORCHINDUCTOR_CACHE_DIR=/root/.cache/inductor`.
  Omitted here: host-specific plumbing (device nodes, group ids, security options, host paths).
- Drafter: `--speculative-config.method dflash`, `num_speculative_tokens 7`, `draft_sample_method probabilistic`,
  drafter attention backend `TRITON_ATTN`; environment `VLLM_USE_V2_MODEL_RUNNER=1`.
- Sly environment: `RADIANCE_CACTUS_DELTA=0`, `RADIANCE_KV_GROUP_SIZE=2`, and the MXFP4 kernel switches for the dense
  layers (`RADIANCE_MXFP4=1`, `RADIANCE_MXFP4_W4A8=1`, `RADIANCE_MXFP4_W4A8_MIN_M=0`, `RADIANCE_MXFP4_DECODE_MAX_M=128`,
  `RADIANCE_MXFP4_SANITIZE=0`, `RADIANCE_LMHEAD_FP8=1`, `RADIANCE_LMHEAD_INT4=1`, `RADIANCE_FUSED_NORM_QUANT=1`,
  `RADIANCE_EMBED_INT8=1`, `RADIANCE_EMBED_BITS=4`, `RADIANCE_MXFP4_A_TILED_MIN_M=513`, `RADIANCE_MXFP4_WPERM=1`,
  `RADIANCE_MXFP4_WIDE_MAX_M=192`, `RADIANCE_ADAPTIVE_WIDTH=perseq`), plus `HIP_VISIBLE_DEVICES=0`,
  `GPU_MAX_HW_QUEUES=1`.

**Probe** (the repository's `bench/core/capture_engine.py`), once per depth, with one warm-up before the first:

```bash
python3 bench/core/capture_engine.py probe --url http://127.0.0.1:8010/v1 --model <served-name> \
  --prompt-file bench/workloads/tmp/codereview-<N>.txt --max-tokens 256 --temperature 1.0 \
  --concurrency 1 --reps 3 --warmup <1 at the first depth, else 0> --prefix-mode unique --api chat \
  --engine vllm --label <arm>-<N> --timeout 1500
```

with `<N>` = 10000, 50000, 100000 and `<arm>` = `dflash-k7` (`EMULATION`) or `dflash-unfused` (`triton_unfused`).

**The Ornith run** in the correction section: `stilldeadcode/radiance:1.16.0` @ `sha256:b1017ce0e615…`, model
`keptn/ornith-1.5-35b-a3b-w4a8@cfed0f8f`, the creator's single-card configuration:

```bash
radiance --model /models/ornith-1.5-35b-a3b-w4a8.rad --host 127.0.0.1 --port 8000 \
  --tp 1 --max-num-seqs 8 --max-model-len 262144 --kv-cache-dtype fp8 \
  --num-speculative-tokens 3 --max-num-batched-tokens 2048 \
  --temp 1.0 --top-p 0.95 --top-k 20 --presence-penalty 1.5
```

Same probe, same fixtures. Its decode and prefill figures use the same client-clock definitions as the vLLM rows,
computed by us from the measured `gen_tokens`, `ttft_s` and `total_s` of each request (so they are tagged
`INFERRED`, in the text and in Figure F5). The rows' own `decode_tok_s` and `prefill_tok_s` fields hold Radiance's
server-side timing (decode means 219.9 / 205.4 / 175.2 tok/s), which we do not quote.

## Appendix C — external figures, for context only

All `CLAIMED`; different setup, not comparable one-to-one with ours.

- `Capicua25x/Ornith-1.5-35B-A3B-MXFP4-Quark-RDNA4` model card: on two R9700s, about 22 tok/s on the emulation
  backend, and 92.5 tok/s with a DFlash drafter and 60.5 tok/s without one on `triton_unfused`, short prompts, one
  client. The same pattern as ours on a different checkpoint and two cards.

## Appendix D — terms

- **MoE (mixture of experts):** layers made of many small feed-forward "experts", of which a router picks a few per
  token (here 8 of 256).
- **MXFP4:** a 4-bit floating-point format in which each block of 32 values shares one 8-bit scale.
- **Backend (MoE backend):** the kernel family vLLM uses to run the expert layers; chosen automatically unless
  `--moe-backend` names one.
- **MTP (multi-token prediction):** a small prediction head built into the model that drafts tokens itself.
- **CUDA graph:** a recorded sequence of GPU kernel launches replayed as one, which removes per-launch overhead (the
  name is kept on AMD GPUs).
- **GTT:** system memory the GPU can map; use above the idle baseline signals VRAM pressure.
