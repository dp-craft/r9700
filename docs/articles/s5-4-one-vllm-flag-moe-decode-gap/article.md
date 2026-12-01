<!-- article
id: S5.4
version: 1
updated: 2026-12-01
published: none
skeleton: docs/analysis/series-s5-vllm-radiance.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# One vLLM flag took a 35B-A3B MXFP4 MoE from 16.6 to 110.2 tok/s decode on one AMD R9700 (6.6× at 10k context)

**On this setup vLLM's default MoE backend for an MXFP4 checkpoint expands every expert to BF16 on every step, and
that was the limit. The speed result is measured with a speculative-decoding drafter, one request at a time; whether
the faster backend's output is correct is not yet checked.**

Dajka Péter (dp-craft) · draft of 2026-12-01 · measurements taken 2026-11-04

**Stack as of the measurement.** AMD Radeon AI PRO R9700 (RDNA4, gfx1201, 32 GB; 32,624 MiB reported), board power cap
210 W, PCIe link 8 GT/s x16 (limited by the slot), CPU governor `powersave` · Ubuntu 24.04, kernel 7.0.0-38-generic,
ROCm 10.1 · image `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` @ `sha256:9744caf31e96…` (vLLM 0.32.0) · model
`amd/Qwen3.5-35B-A3B-MXFP4@2e19c657` with drafter `z-lab/Qwen3.5-35B-A3B-DFlash@52cb554b`, 7 draft tokens per step,
standard (lossless) acceptance · `--max-model-len 262000`, `--gpu-memory-utilization 0.93`, fp8 KV cache, one sequence
at a time · `HIP_FORCE_DEV_KERNARG` not set (`MEASURED`, the run's recorded command line; this is the variable behind
a GPU-fault workaround covered in a forthcoming article, and no fault was logged in these runs) · the model's own chat
template, thinking on. Full configuration in Appendix B.

> **How this was written.** Hardware: self-purchased AMD Radeon AI PRO R9700; no affiliation with or material
> connection to AMD, vLLM, the Sly image, or the model publishers. All benchmark harnesses, analysis, and articles are
> independent work by the author. Drafting: an LLM agent (Claude) drafted this article from the author's benchmark
> reports and the committed result rows; the measurements, the analysis decisions, and the conclusions are the author's.
> Edited and approved by the author (Dajka Péter / dp-craft), who verified the scope, caveats, and final text. Data: the
> full benchmark repository is public at [dp-craft/r9700](https://github.com/dp-craft/r9700), including the raw
> campaign rows (`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`) and the scripts used to run them; all
> values and row labels are also printed inline in Appendix A.

## Summary

On one R9700, the 35B-A3B mixture-of-experts model `amd/Qwen3.5-35B-A3B-MXFP4` decoded at 16.6, 15.4 and 15.8 tok/s
at 10k, 50k and 100k tokens of context under vLLM's default MoE backend for this checkpoint, `EMULATION`. A code
reading that afternoon predicted why: that backend expands all 256 experts of every layer from 4-bit to BF16 on every
forward pass, about 96 GB of memory traffic per step (`INFERRED`). Adding one flag, `--moe-backend triton_unfused`,
lifted decode to 110.2, 92.9 and 67.3 tok/s: 6.6× at 10k and 4.2× at 100k (`INFERRED` ratios of measured means,
3 requests per depth, with a speculative-decoding drafter, one request at a time). It costs 13.7–21.5% of prefill speed
(`INFERRED` from measured means), and its single sanity prompt hit the 300-token cap mid-thought without emitting a final
answer, so treat this as a speed result until a greedy token-agreement check is run.

**Who this is for:** anyone serving a mixture-of-experts checkpoint with MXFP4 weights and MXFP4 activations through
vLLM on an RDNA4 card, deciding whether to set `--moe-backend triton_unfused` and accept its prefill cost. If you serve
FP8 or BF16 MoE weights, or run on a GPU where vLLM has a native MXFP4 MoE kernel, this path probably does not apply;
the log line in the Recommendation tells you either way.

> **Where we started (35B-A3B on R9700, July → November).** This measurement is part of an ongoing R9700 serving
> series (full archive and earlier reports in [dp-craft/r9700](https://github.com/dp-craft/r9700/tree/main/docs/articles)):
> after early `llama.cpp` Vulkan runs and an October transition to the Sly vLLM fork on `ROCm 10.1` for 262k-token
> windows with fp8 KV and speculative decoding, bringing `amd/Qwen3.5-35B-A3B-MXFP4` onto vLLM stalled at 16.6 tok/s
> decode — until one MoE backend flag changed the per-step cost, and a same-day native Radiance run on a 35B-A3B
> fine-tune (`Ornith 1.5 w4a8`) cleared 200 tok/s at 10k and 50k.

## Key table

All rows: Sly 1.9.1 image (vLLM 0.32.0), DFlash drafter with 7 draft tokens, context window 262,000, fp8 KV, 210 W
cap, one request at a time, 256 generated tokens per request, temperature 1.0, cold prompts. Decode and prefill are
the mean of 3 requests (`MEASURED`). Campaign `2026-11-04-1527-ornith15-radiance-vs-sly`, run
`2026-11-04-1557-35b-perf-10k-50k-100k`.

| Context depth (prompt tokens) | Decode, `EMULATION` (tok/s) | Decode, `triton_unfused` (tok/s) | Decode ratio | Prefill, `EMULATION` → `triton_unfused` (tok/s) | Time per decode step (`INFERRED`) | Row labels |
|---|---:|---:|---:|---|---|---|
| 10k (10,157–10,159) | 16.6 | **110.2** | 6.6× (`INFERRED`) | 5,739 → 4,946 (−13.8%, `INFERRED`) | ~173 → ~27 ms | `dflash-k7-10000`, `dflash-unfused-10000` |
| 50k (49,324–49,327) | 15.4 | **92.9** | 6.0× (`INFERRED`) | 4,740 → 3,721 (−21.5%, `INFERRED`) | ~187 → ~32 ms | `dflash-k7-50000`, `dflash-unfused-50000` |
| 100k (97,950–97,953) | 15.8 | **67.3** | 4.2× (`INFERRED`) | 3,679 → 3,175 (−13.7%, `INFERRED`) | ~182 → ~44 ms | `dflash-k7-100000`, `dflash-unfused-100000` |

KV cache capacity at boot (`MEASURED`, server log): 305,666 tokens with `EMULATION`, 448,702 with `triton_unfused`.
Peak VRAM per run (`MEASURED`, sampled): 31,597 and 31,327 MiB of 32,624. The step time is tokens produced per step
(2.88 and 2.95, from the server's draft counters) divided by the decode rate. Ratios and percentage changes are
computed from the unrounded means, so a ratio of the printed values can differ in the last digit: at 100k, 67.3 ÷ 15.8
gives 4.26, while the unrounded means (67.273 and 15.840) give 4.247, printed 4.2×.

## Why it matters: a 3B-active model that decoded like a much larger one

On an agent turn (a 10k–100k-token code-review prompt and a 256-token reasoned reply), generating the reply at 10k took about 15 seconds after prompt read under the default backend, versus about 2.3 seconds with the flag (`INFERRED`, mean of total minus TTFT).

This MoE has 35B parameters total and about 3B active per token (8 of 256 experts per layer, `CLAIMED`, model name and `config.json`), stored in 4-bit MXFP4 (terms in Appendix D). On a bandwidth-limited card, few active weights should mean fast decode; instead it held at about 16 tok/s across depths. The cause was a setting, not the card. Whether any 35B could reach about 200 tok/s here is corrected later, as our first written answer was wrong.

## Setup

Both runs used one R9700 on a desktop with Chrome and PyCharm open, capped at 210 W (the card's minimum vs a 300 W default; uncapped was not measured).

The engine is Sly (`ghcr.io/slybase/vllm-sly-radiance`, here 1.9.1, reporting vLLM 0.32.0), a community RDNA4 build whose custom MXFP4 kernels cover only dense layers (`CLAIMED`, its README). MoE expert layers go through vLLM's own selector, which we read in this image without diffing upstream; Sly's README notes stock vLLM also emulates MXFP4 in BF16 on RDNA4 (`CLAIMED`). Native Radiance, used in the later correction run, is a separate engine and `.rad` model format.

Both runs enabled DFlash speculative decoding: a 6-layer drafter (`CLAIMED`) proposes 7 tokens per step and the 35B verifies 8 tokens (1 + 7) per pass, with Cactus (Sly's optional lossy speculative acceptance) off (δ 0) for lossless sampling. Both used profile `sly-amd/qwen35-35b-a3b-mxfp4-dflash`; recorded command lines differ only by `--moe-backend triton_unfused` (Appendix B).

## Method

- **Provenance tags.** Throughout this article, `MEASURED` marks values recorded directly from our runs on this card, `INFERRED` marks ratios, differences, break-even crossings, or analytical estimates derived from them, and `CLAIMED` marks external specs, model-card facts, or stopping goals.

- **Workload.** Code-review prompts at 10k, 50k and 100k nominal tokens (exact tokenized lengths in the key table), generating 256 tokens per request at temperature 1.0 with thinking on.
- **Cold prompts.** Unique prefixes per request prevented cache hits (0 cached tokens per the run report and server counter); real multi-turn sessions differ (see Limits).
- **Repetitions and load.** One boot per backend, one warm-up request before 10k, then 3 sequential requests (concurrency 1) per depth; we report means of 3 (per-request rows in Appendix A).
- **Metric definitions.** Client-clock timings throughout (vLLM returns none): *TTFT* = send to first streamed token; *Prefill* = prompt tokens ÷ TTFT; *Decode* = (generated tokens − 1) ÷ (total time − TTFT), including drafter and verify work; *Total* = send to last token.
- **Step time and tokens per step** (`INFERRED`). Tokens per step = 1 + accepted ÷ draft steps across the whole run (2.88 for `EMULATION`, 2.95 for `triton_unfused`; Appendix A counters include warm-up and a 300-token sanity prompt). Step time = tokens per step ÷ decode rate, applied across all depths.
- **Memory.** VRAM and GTT were sampled once per second.
- **What was not tuned.** Draft length (7, copied from our 27B profile), 210 W cap, CPU governor and PCIe link were left fixed; other MXFP4 MoE backends in this image require other GPUs or reject this model's activation.
- **What was discarded, and why.** Three runs without DFlash (no drafter on both backends, plus the model's built-in multi-token-prediction head) logged `Capturing CUDA graphs (FULL): 0it` and ran ungraphed, so launch overhead masked backend cost. Both quoted DFlash runs captured graphs (untested candidate cause, `INFERRED`: capture sizes start at 8 tokens, matching a 1 + 7 verify step; the cause remains open). We exclude those ungraphed runs, which briefly misled us that `EMULATION` was not the bottleneck before the DFlash runs overturned it.

## Results

All figures in this section are `MEASURED` means of 3 requests from the two runs in the key table unless tagged.

### Decode rose 6.6× at 10k and 4.2× at 100k with one flag

`EMULATION` held flat at 15.4–16.6 tok/s across an about tenfold context increase, pointing to a fixed per-pass cost independent of KV depth (see "Why it happens"). `triton_unfused` decoded at 110.2, 92.9 and 67.3 tok/s at 10k, 50k and 100k: 6.6×, 6.0× and 4.2× faster (`INFERRED` from unrounded means; do not apply the 10k ratio to 100k).

Two cells show wide per-request spread: 110.97, 91.39, 76.31 tok/s at 50k `triton_unfused` and 19.22, 14.22, 14.08 at 100k `EMULATION`, while two other cells rose from rep 0 to rep 2 (10k `EMULATION` and 100k `triton_unfused`; Appendix A). Because per-request acceptance was not logged, sampling variance at temperature 1.0 is the likely source (`INFERRED`); means of 3 carry that spread.

Step time fell about 6.5× at 10k (`INFERRED`), from ~173 ms to ~27 ms, while tokens per step barely moved (2.88 vs 2.95), confirming per-step cost drove the gain.

![Paired horizontal bar chart, three rows for 10k, 50k and 100k tokens of context. Default backend (EMULATION) decode bars at 16.6, 15.4 and 15.8 tokens per second; triton_unfused bars at 110.2, 92.9 and 67.3, marked 6.6×, 6.0× and 4.2× faster. A second panel shows prefill falling from 5,739 to 4,946, 4,740 to 3,721 and 3,679 to 3,175 tokens per second, marked −13.8%, −21.5% and −13.7%.](img/F1.svg)

> **Figure F1.** Mean decode (left, with per-request dots) and prefill (right; tight per-request spread in Appendix A) at three depths, DFlash drafter, concurrency 1. Decode rose 6.6× at 10k, 6.0× at 50k and 4.2× at 100k while prefill slowed 13.8%, 21.5% and 13.7% (`INFERRED` from unrounded means); three depths, no curve fit.

### Prefill slowed at every depth, shrinking the whole-request gain from 3.9× to 1.2×

Prefill slowed across all three depths (Key table; Figure F1), lifting TTFT from 1.77 to 2.05 s at 10k, 10.41 to 13.25 s at 50k and 26.63 to 30.85 s at 100k. The larger 50k drop (−21.5% vs −13.8% and −13.7%, `INFERRED`) is unexplained, and tight per-request values (Appendix A) rule out noise. Why `triton_unfused` prefill is slower is unprofiled; one candidate (`INFERRED`) is launching separate kernels instead of `EMULATION`'s single expansion followed by the fused MoE kernel.

For a whole cold request (prompt plus 256 generated tokens), total time fell from 17.1 to 4.4 s at 10k (3.9× faster), 27.1 to 16.1 s at 50k (1.7×) and 43.1 to 34.7 s at 100k (1.2×, all `INFERRED` ratios; Figure F2). At 100k, prompt reading dominates the request.

![Stacked horizontal bars, six rows (two backends at three depths), each split into prompt time and generation time. Totals: 17.1 vs 4.4 seconds at 10k, 27.1 vs 16.1 at 50k, 43.1 vs 34.7 at 100k. Under each triton_unfused bar, the extra prompt time with the flag: +0.28, +2.85 and +4.22 seconds.](img/F2.svg)

> **Figure F2.** Cold-request total time split into prompt read (TTFT) and generation (tokens 2–256, `INFERRED`, lighter shade; phase colours, not backend colours), means of 3. Extra prompt time with the flag (+0.28, +2.85 and +4.22 s, `INFERRED`) sits under each bar; total time is 3.9× faster at 10k (17.1 vs 4.4 s) vs 1.2× at 100k (43.1 vs 34.7 s, `INFERRED`).

### The flag won total time at every depth once a reply passed about 7, 53 or 88 tokens

Because the flag adds prompt time (+0.28 s at 10k, +2.85 s at 50k, +4.22 s at 100k; `INFERRED` TTFT differences) while saving about 51, 54 and 48 ms per generated token (`INFERRED` from mean decode rates), it breaks even past about 7 tokens at 10k, 53 at 50k and 88 at 100k (`INFERRED`: 1 + extra TTFT ÷ saving per token, counting the first token arriving with TTFT, assuming cold prompts and constant decode; Figure F3). All three crossings sit inside our 256-token replies.

![Three line charts of request time against reply length from 1 to 256 tokens. In each, the default backend starts lower and rises steeply; triton_unfused starts higher and rises slowly. The lines cross at about 7 tokens at 10k, 53 at 50k and 88 at 100k. Measured 256-token totals: 17.1 and 4.4 seconds at 10k, 27.1 and 16.1 at 50k, 43.1 and 34.7 at 100k.](img/F3.svg)

> **Figure F3.** Estimated request time over 1–256 tokens (`TTFT + (reply length − 1) ÷ decode rate`, `INFERRED` dashed lines using mean rates on separate panel scales; formula in footer) vs measured 256-token mean totals (dots, ending slightly above lines from per-request averaging). Crossings sit at about 7, 53 and 88 tokens (`INFERRED`); past the crossing the flag wins (10k starts 0.28 s apart).

### The KV pool grew by about half, and at least 1 GiB of VRAM stayed free

At boot, `triton_unfused` allocated 448,702 KV tokens against 305,666 for `EMULATION` (`MEASURED`, server log; +47% `INFERRED`, or 1.71 vs 1.17 full 262,000-token windows — Qwen3.5's hybrid attention/SSM architecture stores ~143k extra tokens inside ~1.5 GiB). Why is untraced; one untested candidate (`INFERRED`) is that `EMULATION`'s transient per-layer BF16 expansion (about 1.6 GB per layer) reduces memory left after vLLM's profiling pass.

| Backend | KV pool at boot (tokens) | Sessions at 262,000 | Peak VRAM (MiB) | Free VRAM at peak (MiB, `INFERRED`) | Peak GTT (MiB) |
|---|---:|---:|---:|---:|---:|
| `EMULATION` | 305,666 | 1.17 | 31,597 | 1,027 | 279 |
| `triton_unfused` | 448,702 | 1.71 | 31,327 | 1,297 | 180 |

Memory columns are per-run peaks (1 s sampling; free VRAM is 32,624 minus peak). At least 1,027 MiB stayed free with zero GPU faults. Peak GTT (279 and 180 MiB) exceeded the 48 MiB of a same-day 27B run with Chrome and PyCharm closed; the open desktop is one untraced candidate. Boot-to-ready times (168 s and 399 s) are omitted from the comparison table because they include unrecorded persistent compile-cache misses and do not measure backend cost.

## Why it happens: the default backend expands all 256 experts on every step

Image code reading explains the mechanism and model-config arithmetic bounds its cost; the flag test matched the direction but beat the size estimate.

**Which setups land on `EMULATION`.** The checkpoint requests MXFP4 weights and activations. vLLM's MXFP4 selector checks MXFP4-activation backends ahead of BF16-activation ones, and both native MXFP4 kernels ahead of `EMULATION` (AITER on Instinct gfx950, CUTLASS on CUDA) reject gfx1201; `EMULATION` registers as an MXFP4-activation backend and wins auto-selection (`Using 'EMULATION' Mxfp4 MoE backend` / `This will dequantize weights on the fly`). Other formats or GPUs take different paths.

**What `EMULATION` does per step.** On every forward pass across all 40 layers, `EMULATION` dequantizes all 256 experts to a transient BF16 buffer one layer at a time, runs Triton fused-MoE, and discards the copy. It requires ~96 GB of memory *traffic* per step regardless of routed experts or context depth.

**The arithmetic** (`INFERRED` from `config.json`: hidden size 2048, expert width 512, 3 matrices per expert — gate, up, down — 256 experts, 40 layers):

| Item per forward pass | Estimate |
|---|---:|
| BF16 bytes written by dequantization, 40 layers (1.61 GB/layer) | 64.4 GB |
| Packed 4-bit weights and scales read | ~17.1 GB |
| BF16 expert bytes read by GEMM: 8 verify tokens (1 + 7) touch ~57 of 256 experts/layer, 22%, if independent | ~14.5 GB |
| **Total** | **~96 GB** |
| Time at 640 GB/s memory bandwidth (`CLAIMED`, press listings), 100% efficiency | ~150 ms |
| Measured step time at 10k (`INFERRED` from measured rates and counters) | ~173 ms |

(Computing 57.4/256 × 64.4 GB gives 14.4 GB vs 14.5 GB in the diagnosis report, leaving ~96 GB unchanged.) Sitting just below the ~173 ms 10k step (~23 ms overhead, near `triton_unfused`'s ~27 ms step; `INFERRED` arithmetic, not a profile) fits a bandwidth floor, alongside flat decode (15.4–16.6 tok/s) and prefill amortized across thousands of prompt tokens.

![Paired horizontal bars, three rows for 10k, 50k and 100k. Default backend steps of about 173, 187 and 182 milliseconds, with a line at 150 across all rows marking the estimated expansion floor; triton_unfused steps of about 27, 32 and 44 milliseconds.](img/F4.svg)

> **Figure F4.** Estimated decode step time (`INFERRED`: run-wide tokens per step ÷ mean decode rate), with a ~150 ms reference line for full-efficiency 640 GB/s expert expansion across all depths (`INFERRED`, not a profile). `EMULATION` stays flat while `triton_unfused` grows with context.

**Why the flag helps.** `triton_unfused` passes RDNA's device check and accepts SiLU, but not MXFP4 activations, so vLLM logs `Falling back to 'TRITON_UNFUSED' with BF16 activations`. Our reading (`INFERRED`, unprofiled) is that it dequantizes only routed experts from 4-bit weights. Removing the fixed expansion makes context-dependent work visible (~27 ms step at 10k vs ~44 ms at 100k, `INFERRED`), narrowing the speedup from 6.6× to 4.2×.

**Prediction, then test.** Our diagnosis report proposed this flag first and predicted 40–60 ms steps and 40–80 tok/s decode; the test hit about 27 ms and 110.2 tok/s at 10k.

## A different 35B stack did reach ~200 tok/s on this card at 10k and 50k

The ~200 tok/s figure was our stopping target (`CLAIMED`: a goal, not a limit; roughly double a dense 27B baseline omitted because three reports disagree on it). On 2026-11-04, an earlier deep-dive projected 110–170 tok/s (`INFERRED`) and a follow-up configuration report initially found no 35B candidate near 200 tok/s; at Qwen's corrected ~27 ms 10k step (revised from 37 ms), 200 tok/s needs ~5.4 tokens per step vs 2.95 measured (`INFERRED`), and we stopped tuning Qwen there rather than proving a ceiling.

A same-day run overturned that wider verdict: `keptn/ornith-1.5-35b-a3b-w4a8` on native Radiance 1.16.0 (built-in 3-token MTP head, same card, 210 W cap and probe) decoded at **219.8, 205.0 and 174.5 tok/s** and prefilled at 13,059, 8,029 and 5,301 tok/s at 10k, 50k and 100k (`INFERRED`, client-clock rates recomputed from measured times as for vLLM; Appendix B). That cleared the target at 10k and 50k. Our follow-up report now carries a dated correction recording this missed single-card configuration and the 37 → 27 ms fix. This does **not** show Radiance beats vLLM: model, engine, weight format, activations and drafter all changed together, and Ornith's coding quality is untested.

![Ornith-1.5-35B-A3B w4a8 on native Radiance 1.16.0: dot plot of nine requests at 10k, 50k and 100k tokens of context, on an axis from 140 to 240, with mean ticks at 219.8, 205.0 and 174.5 tokens per second and a line at the 200 tokens-per-second target.](img/F5.svg)

> **Figure F5.** Ornith-1.5-35B-A3B w4a8 on native Radiance 1.16.0 (3-token MTP head): individual requests (hollow dots) and means of 3 (219.8, 205.0, 174.5 tok/s; `INFERRED` client-clock rates from measured times, Appendix A). Axis runs 140–240 tok/s (not Figure F1's scale); vertical line marks the ~200 tok/s target (`CLAIMED`), not a card limit. Model, engine, format, activations and drafter all differ from Figure F1.

## Where the flag loses or does nothing

- **Prefill and short replies.** TTFT rose at every depth (1.77 → 2.05 s at 10k, 26.63 → 30.85 s at 100k), so cold-prompt replies under about 88 tokens at 100k (`INFERRED`) lose on total time.
- **Long cold prompts.** At 100k with a 256-token reply, total time fell only 1.2× (43.1 → 34.7 s, `INFERRED`).
- **Arithmetic precision.** Experts run BF16 activations instead of the checkpoint's calibrated MXFP4; output impact is unmeasured.
- **The ~200 tok/s target (`CLAIMED`).** Best measured here was 110.2 tok/s at 10k; we stopped tuning there, not a proven limit.
- **Multi-token prediction.** Not tried with this flag on Qwen; on Ornith 1.5 MXFP4 (unquantized BF16 head experts), `triton_unfused` failed to load (`not supported for unquantized MoE`), as did `triton` and `aiter` across three boots. Upstream vLLM also comments `"TRITON_UNFUSED has bug with MTP support"` on non-ROCm paths (unrelated to our load error).
- **Endorsement.** Neither AMD nor vLLM recommends this flag on RDNA4; a community `Capicua25x` Hugging Face model card does (`CLAIMED`), and our launcher profile keeps `EMULATION` by default.

## What we have not proven, and what each gap changes

- **Correctness of `triton_unfused`.** Only one sanity prompt ran (`"What is 17*23?"` and reversing a string): reasoning reached 391 and `s[::-1]` before hitting the 300-token limit mid-thought, with no final answer. *What it changes:* treat this as a speed result until greedy token-agreement or graded coding tasks run against `EMULATION`.
- **Drafter only.** Both runs used DFlash (8 tokens/step); ungraphed no-drafter runs cannot isolate backend cost. *What it changes:* single-token decode speedup is unmeasured here, though `Capicua25x` reports the same pattern without a drafter (`CLAIMED`, Appendix C).
- **Concurrency 1.** Sequential requests. *What it changes:* batching shares `EMULATION`'s fixed per-pass cost across users, narrowing the decode gap while prefill cost stays (`INFERRED`); test at target concurrency.
- **Three depths.** Repo rules require four depths to fit a curve, so nothing is projected past 100k. *What a fourth depth adds:* whether `triton_unfused` keeps slowing past 100k (110.2 → 67.3 vs flat `EMULATION`) in 200k-token sessions.
- **256-token replies.** *What it changes:* longer replies move total-time gains closer to the decode ratio than 1.2–3.9× (`INFERRED`).
- **Cold prompts.** *What it changes:* on cached multi-turn sessions, prefill cost hits only new tokens (`INFERRED`); prefix reuse is untested here.
- **Three requests per depth, one boot.** *What it changes:* wide spread in two cells leaves uncertainty in the means (Appendix A).
- **One model, image and card.** Check the server log on any other checkpoint, vLLM build or GPU.
- **Shared desktop.** Chrome and PyCharm were open. *What we checked:* at least 1,027 MiB VRAM stayed free with zero GPU faults; GTT peaked at 279 and 180 MiB (vs 48 MiB on a closed-desktop 27B run), cause untraced.

## Recommendation

For a 32 GB RDNA4 card running `amd/Qwen3.5-35B-A3B-MXFP4` on Sly 1.9.1 (vLLM 0.32.0) with DFlash, concurrency 1 and 10k–100k prompts:

1. **Check the MoE backend log.** `Using 'EMULATION' Mxfp4 MoE backend` means every step dequantizes all experts.
2. **Set `--moe-backend triton_unfused` if replies exceed about 90 tokens.** Expect 110.2 instead of 16.6 tok/s decode at 10k and 67.3 instead of 15.8 at 100k (with DFlash), slower prefill and a larger KV pool; cold prompts with replies under about 7 tokens at 10k or 88 at 100k lose on total time (`INFERRED`). If running **without** DFlash, make sure `cudagraph_capture_sizes` includes `1` (do not start at `8`) and do not expect the DFlash-multiplied `110.2 tok/s`.
3. **Verify output before production use.** Activations switch from 4-bit to BF16; run greedy token-agreement checks against `EMULATION` on your prompts.
4. **Measure multi-user concurrency directly;** batching should narrow the decode gap.
5. **Do not count on ~200 tok/s (`CLAIMED`) from this stack as tested** (best measured: 110.2 tok/s at 10k, unoptimized further). Only Ornith 1.5 w4a8 on native Radiance 1.16.0 reached that range here (219.8 and 205.0 tok/s at 10k and 50k, 174.5 at 100k, `INFERRED`, quality untested); if you run native Radiance alongside a desktop, raise `--gpu-headroom-mib` above its default of 96 (which left only 113 MiB free at peak before Chrome and GNOME Shell crashed; higher headroom is unmeasured and reduces KV capacity).

## Reproduce

The full benchmark repository is public at [dp-craft/r9700](https://github.com/dp-craft/r9700); stack details, recorded commands and flags (Appendix B), and all per-request values with row labels (Appendix A) are also inline. Campaign [`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly) holds the raw files under `results/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-k7/results.jsonl` and `.../dflash-unfused/results.jsonl`.

Measurement rules and the GPU memory-fault workaround (`HIP_FORCE_DEV_KERNARG`) will be covered in forthcoming articles in this series.

## Corrections

None yet.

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

---

*Provenance.* Campaign `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly` (runs 2026-11-04 15:57 and 17:30) and
its write-up of 2026-11-04 17:46; diagnosis and follow-up research reports of 2026-11-04. Engine image
`ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (vLLM 0.32.0).
