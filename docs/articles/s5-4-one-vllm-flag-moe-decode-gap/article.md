<!-- article
id: S5.4
version: 1
updated: 2026-11-24
published: none
skeleton: docs/analysis/series-s5-vllm-radiance.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# One vLLM flag took a 35B-A3B MXFP4 MoE from 16.6 to 110.2 tok/s decode on one AMD R9700 (6.6× at 10k context)

**On this setup vLLM's default MoE backend for an MXFP4 checkpoint expands every expert to BF16 on every step, and
that was the limit. The speed result is measured with a speculative-decoding drafter, one request at a time; whether
the faster backend's output is correct is not yet checked.**

[OWNER: name] · draft of 2026-11-24 · measurements taken 2026-11-04

**Stack as of the measurement.** AMD Radeon AI PRO R9700 (RDNA4, gfx1201, 32 GB; 32,624 MiB reported), board power cap
210 W, PCIe link 8 GT/s x16 (limited by the slot), CPU governor `powersave` · Ubuntu 24.04, kernel 7.0.0-38-generic,
ROCm 10.1 · image `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` @ `sha256:9744caf31e96…` (vLLM 0.32.0) · model
`amd/Qwen3.5-35B-A3B-MXFP4@2e19c657` with drafter `z-lab/Qwen3.5-35B-A3B-DFlash@52cb554b`, 7 draft tokens per step,
standard (lossless) acceptance · `--max-model-len 262000`, `--gpu-memory-utilization 0.93`, fp8 KV cache, one sequence
at a time · `HIP_FORCE_DEV_KERNARG` not set (`MEASURED`, the run's recorded command line; this is the variable behind
a GPU-fault workaround covered in the next article, and no fault was logged in these runs) · the model's own chat
template, thinking on. Full configuration in Appendix B.

> **How this was written.** Hardware: [OWNER: how the R9700 was obtained, and any affiliation with or material
> connection to AMD, vLLM, the Sly image or the model publishers; state "none" if none]. Drafting: an LLM agent
> (Claude) drafted this article from the author's benchmark reports and the committed result rows; the measurements,
> the analysis decisions and the conclusions are the author's. [OWNER: who edited the draft, and what was changed.] Data: the
> repository that holds the rows is not public yet. The values, their row labels and the campaign stamp are printed
> here so they can be matched when it is.

## Summary

On one R9700, the 35B-A3B mixture-of-experts model `amd/Qwen3.5-35B-A3B-MXFP4` decoded at 16.6, 15.4 and 15.8 tok/s
at 10k, 50k and 100k tokens of context under vLLM's default MoE backend for this checkpoint, `EMULATION`. A code
reading that afternoon predicted why: that backend expands all 256 experts of every layer from 4-bit to BF16 on every
forward pass, about 96 GB of memory traffic per step (`INFERRED`). Adding one flag, `--moe-backend triton_unfused`,
lifted decode to 110.2, 92.9 and 67.3 tok/s: 6.6× at 10k and 4.2× at 100k (`INFERRED` ratios of measured means,
3 requests per depth, with a speculative-decoding drafter, one request at a time). It costs 13.7–21.5% of prefill speed
(`INFERRED` from measured means), and its output has had only a sanity prompt, so treat it as a speed result until a
token-agreement check is run.

**Who this is for:** anyone serving a mixture-of-experts checkpoint with MXFP4 weights and MXFP4 activations through
vLLM on an RDNA4 card, deciding whether to set `--moe-backend triton_unfused` and accept its prefill cost. If you serve
FP8 or BF16 MoE weights, or run on a GPU where vLLM has a native MXFP4 MoE kernel, this path probably does not apply;
the log line in the Recommendation tells you either way.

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

The request shape is an agent's turn: a code-review prompt of 10k to 100k tokens, and a reply that starts with the
model's reasoning. At 10k, generating a 256-token reply took about 15 seconds after the prompt was read under the
default backend, and about 2.3 seconds with the flag (`INFERRED` from the measured times: the mean of total time minus time to
first token per request).

The model is a mixture of experts (MoE): 35B parameters in total, about 3B active per token (the "A3B" in its name),
because each token is routed to 8 of 256 experts per layer (`CLAIMED`, model name and `config.json`). Its weights are
stored in MXFP4, a 4-bit floating-point format in which each block of 32 values shares one scale (`CLAIMED`, the OCP
microscaling format). Few active parameters per token should mean fast decode on a card whose limit is memory
bandwidth. On this card, with this image, it did not: the 35B decoded at about 16 tok/s at every depth we tried.

The question was whether the card, the engine or a setting was at fault. The answer was a setting. A second question,
whether any 35B could reach about 200 tok/s on this card, is answered later, because our first written answer to it
was wrong.

## Setup

One R9700 in a desktop that also ran the operator's session (Chrome and PyCharm were open during these two runs).
The board power cap was 210 W, the card's minimum and the operator's standing setting on this box (the default is
300 W); it applied to both runs, and we did not measure uncapped.

The engine is Sly (`ghcr.io/slybase/vllm-sly-radiance`, here 1.9.1, which reports vLLM 0.32.0): a community build of
vLLM for RDNA4 whose own MXFP4 kernels cover only the dense (non-expert) layers (`CLAIMED`, its README). Native
Radiance, which appears later in this article, is a separate engine with its own command line and its own model
format (`.rad`); our vLLM launcher does not drive it. The MoE expert layers in Sly go through vLLM's own backend selection, which is where this
story sits. We read that selection code in the vLLM 0.32.0 shipped in the Sly image and did not diff it against
upstream; Sly's README says stock vLLM emulates MXFP4 in BF16 on RDNA4 (`CLAIMED`), which suggests upstream behaves
the same.

Speculative decoding was on in both runs: DFlash, a separate 6-layer drafter model, proposes 7 tokens per step and the
35B checks those 7 plus one token of its own in a single forward pass (8 tokens per step), keeping the drafted tokens
it agrees with. Sly's lossy acceptance option ("Cactus") was off (δ 0), so acceptance is the standard lossless rule:
the output follows the 35B's own sampling distribution.

Both runs used the same launcher profile (`sly-amd/qwen35-35b-a3b-mxfp4-dflash`); the second added
`--moe-backend triton_unfused`. The two recorded command lines differ only in that flag. The exact command, flags and
probe are in Appendix B.

## Method

- **Workload.** A code-review prompt padded to about 10k, 50k and 100k tokens (real prompt lengths 10,157–10,159,
  49,324–49,327 and 97,950–97,953 tokens after tokenization). Each request generates exactly 256 tokens at
  temperature 1.0; with thinking on, each reply begins with the model's reasoning.
- **Cold prompts.** Every request gets a unique prefix, so nothing is served from the prefix cache (0 cached tokens:
  the server counter for the `triton_unfused` run, and the same for both runs per our run report). This is not the
  shape of a real agent session, where earlier turns are cached; see Limits.
- **Repetitions and load.** One server boot per backend, one untimed warm-up request at the first depth to exclude
  kernel compilation, then 3 requests per depth, one at a time (concurrency 1, a single user). We quote the mean of
  the 3 requests; every request is listed in Appendix A.
- **Metric definitions.** vLLM returns no server-side timings, so all rates come from the client's clock.
  *Time to first token (TTFT)* runs from sending the request to the first streamed token. *Prefill rate* is prompt
  tokens ÷ TTFT. *Decode rate* is (generated tokens − 1) ÷ (total request time − TTFT), so it includes the drafter's
  work and the verification passes. *Total time* is the full request, prompt to last token.
- **Step time and tokens per step** (`INFERRED`). Tokens per step = 1 + accepted draft tokens ÷ draft steps, from the
  server's counters over the whole run, including the warm-up (and, for `triton_unfused`, a 300-token sanity prompt):
  1 + 1,518 ÷ 807 = 2.88 for `EMULATION` and 1 + 1,734 ÷ 888 = 2.95 for `triton_unfused`. Step time = tokens per step
  ÷ decode rate. One acceptance figure is applied to every depth, which is an approximation.
- **Memory.** VRAM and GTT (system memory the GPU maps when VRAM runs short) were sampled once per second during each
  run.
- **What was not tuned.** The draft length (7) was copied from our 27B setup, not tuned for this model. Power cap,
  CPU governor and PCIe link were left as found. No other native MXFP4 MoE backend could be tried: every other one in
  this image is gated to other GPUs or rejects this model's activation function (see "Why it happens").
- **What was discarded, and why.** Three further runs of this model (no drafter with each backend, and the model's own
  multi-token-prediction head) logged `Capturing CUDA graphs (FULL): 0it`: they ran without the captured full-model
  graph that both drafter runs had, so each step also paid the launch overhead a graph removes, which hides backend
  differences. Their decode rates do not measure backend cost, and we do not use them. An interim conclusion drawn
  from the two no-drafter runs, that `EMULATION` was not the main cause, was wrong; the two drafter runs overturned it
  the same afternoon. Why no graph was captured is open. One untested candidate (`INFERRED`): the recorded graph
  sizes start at 8 tokens, which a drafter step fills (1 + 7) and a single-token step does not. The two runs quoted
  here both logged a captured graph.

## Results

All figures in this section are `MEASURED` means of 3 requests from the two runs in the key table unless tagged.

### Decode rose 6.6× at 10k and 4.2× at 100k with one flag

`EMULATION` held decode between 15.4 and 16.6 tok/s across an about tenfold change in context. `triton_unfused`
decoded at 110.2 tok/s at 10k, 92.9 at 50k and 67.3 at 100k. The ratio is 6.6× at 10k (110.2 vs 16.6), 6.0× at 50k
(92.9 vs 15.4) and 4.2× at 100k (67.3 vs 15.8), all `INFERRED` from the unrounded means of the row pairs in the key
table. Quote the pair
with the depth; the 10k ratio does not hold at 100k.

The flat line under `EMULATION` is a clue in itself. A cost that does not grow with context is a cost paid per forward
pass regardless of what is in the KV cache, which is what the code reading predicted (see "Why it happens").

The spread between requests is wide in two cells. At 50k, `triton_unfused` requests decoded at 110.97, 91.39 and
76.31 tok/s; at 100k, `EMULATION` requests decoded at 19.22, 14.22 and 14.08 tok/s. Both fall request by request, but
other cells run the other way (61.15, 70.19, 70.48 tok/s for `triton_unfused` at 100k; 15.58, 17.07, 17.28 for
`EMULATION` at 10k), so we see no consistent drift within a run, though 3 requests cannot rule one out. Per-request
draft acceptance was not recorded; with
sampling at temperature 1.0 it varies from request to request, which is the likely source (`INFERRED`). With 3
requests per cell the means carry that uncertainty; the per-request values are in Appendix A.

The step time tells the same story in different units (`INFERRED`): about 173 ms per decode step at 10k under
`EMULATION`, about 27 ms with the flag (about 6.5× shorter, `INFERRED`). Tokens per step barely changed (2.88 vs 2.95), so the drafter's acceptance is
not what moved; the cost of each step is.

![Paired horizontal bar chart, three rows for 10k, 50k and 100k tokens of context. Default backend (EMULATION) decode bars at 16.6, 15.4 and 15.8 tokens per second; triton_unfused bars at 110.2, 92.9 and 67.3, marked 6.6×, 6.0× and 4.2× faster. A second panel shows prefill falling from 5,739 to 4,946, 4,740 to 3,721 and 3,679 to 3,175 tokens per second, marked −13.8%, −21.5% and −13.7%.](img/F1.svg)

> **Figure F1.** Decode rate for the two MoE backends at three context depths (bars: mean of 3 requests; dots: each
> request), with the mean prefill rate in the aligned right panel (no dots there: the three requests of a cell differ
> by a few tok/s, Appendix A). The decode gain is 6.6× at 10k (110.2 vs 16.6 tok/s), 6.0× at 50k and narrows to 4.2× at
> 100k (67.3 vs 15.8); prefill is 13.8%, 21.5% and 13.7% slower with the flag (ratios and percentages `INFERRED`, from
> the unrounded means). Every bar is with the DFlash drafter, one request at a time. Three depths, so no curve is
> fitted.

### Prefill got 13.7–21.5% slower, and the per-request gain shrank from 3.9× to 1.2× with depth

The flag is not free. Prefill fell from 5,739 to 4,946 tok/s at 10k, from 4,740 to 3,721 at 50k and from 3,679 to
3,175 at 100k (−13.8%, −21.5% and −13.7%, `INFERRED`). Time to first token rose from 1.77 to 2.05 s at 10k, from 10.41
to 13.25 s at 50k and from 26.63 to 30.85 s at 100k. The penalty is largest at 50k, not at the deepest point; we have
no explanation for that, and the per-request prefill values are tight (Appendix A), so it is not request noise. Why
`triton_unfused` prefill is slower at all is also unmeasured. One candidate (`INFERRED`, unprofiled): during prefill,
`EMULATION`'s fixed expansion is spread over thousands of tokens and is followed by the fused MoE kernel, while
`triton_unfused` runs its steps as separate kernels.

For a whole request (cold prompt plus 256 generated tokens) the two effects pull in opposite directions. Total time
fell from 17.1 to 4.4 s at 10k (3.9× faster), from 27.1 to 16.1 s at 50k (1.7×) and from 43.1 to 34.7 s at 100k
(1.2×) (ratios `INFERRED`). At 100k the cold prompt takes most of the request, so the decode gain moves the total much
less than the 4.2× decode ratio suggests.

![Stacked horizontal bars, six rows (two backends at three depths), each split into prompt time and generation time. Totals: 17.1 vs 4.4 seconds at 10k, 27.1 vs 16.1 at 50k, 43.1 vs 34.7 at 100k. Under each triton_unfused bar, the extra prompt time with the flag: +0.28, +2.85 and +4.22 seconds.](img/F2.svg)

> **Figure F2.** Each bar is one backend at one depth, split into time to first token (reading the prompt) and
> generation time (tokens 2–256; the first token arrives with the time to first token), means of 3 requests; the
> generation segment is total time minus time to first token (`INFERRED`, drawn lighter). The two segment colours mark
> the two phases, not the backends of the other figures. The flag shrinks the generation segment at every depth and
> lengthens the prompt segment, by 0.28, 2.85 and 4.22 s at 10k, 50k and 100k (`INFERRED`, differences of the means,
> printed under the flag's bars); at
> 100k the request is 1.2× faster in total (43.1 vs 34.7 s), against 3.9× at 10k (17.1 vs 4.4 s) (ratios `INFERRED`).

### The flag won total time at every depth once a reply passed about 7, 53 or 88 tokens

The decision is decode against prefill, and the two meet at a reply length. With the flag, the prompt costs extra
seconds (0.28 s at 10k, 2.85 s at 50k, 4.22 s at 100k: the TTFT differences of the means, `INFERRED`) and every
generated token saves time (about 51, 54 and 48 ms per token at the measured decode rates, `INFERRED`). The flag pays for itself once a reply is
longer than about 7 tokens at 10k, 53 tokens at 50k and 88 tokens at 100k (`INFERRED`: 1 + extra TTFT ÷ saving per
token, from the means, where the 1 counts the first token, which arrives with the TTFT; the estimate assumes a cold
prompt and a constant decode rate over the reply). All three break-even points sit
inside the 256 tokens we measured, and the measured totals agree: the flag won every depth.

![Three line charts of request time against reply length from 1 to 256 tokens. In each, the default backend starts lower and rises steeply; triton_unfused starts higher and rises slowly. The lines cross at about 7 tokens at 10k, 53 at 50k and 88 at 100k. Measured 256-token totals: 17.1 and 4.4 seconds at 10k, 27.1 and 16.1 at 50k, 43.1 and 34.7 at 100k.](img/F3.svg)

> **Figure F3.** Three small panels, one per depth, each with its own time scale. Each line is TTFT + (reply length − 1)
> ÷ decode rate for one backend (the first token arrives with the TTFT), from the measured means, over 1–256 generated
> tokens; the dots are the measured 256-token totals. The lines use the mean decode rate of the 3 requests, so they
> end at or slightly below the measured mean totals. The legend marks the lines "estimate, INFERRED": they are this
> calculation, not measurements (drawn dashed; the formula is in the figure's footer). The lines cross at about 7, 53 and 88 tokens (`INFERRED`); past the crossing
> the flag is faster. At 10k the two lines start 0.28 s apart, so the crossing sits at the left edge of its panel.

### The KV pool grew by about half, and at least 1 GiB of VRAM stayed free

The flag also changed how much KV cache vLLM could allocate at boot: 305,666 tokens with `EMULATION` and 448,702 with
`triton_unfused` (`MEASURED`, server log), +47% (`INFERRED`), or 1.17 and 1.71 full-length sessions at the
262,000-token window. We did not trace why the pool grew. One candidate (`INFERRED`, untested): vLLM sizes the KV pool
from the memory left after a profiling pass, and `EMULATION`'s per-layer BF16 expansion (about 1.6 GB per layer by the
arithmetic below) would count against it.

| Backend | KV pool at boot (tokens) | Sessions at 262,000 | Peak VRAM (MiB) | Free VRAM at peak (MiB, `INFERRED`) | Peak GTT (MiB) | Boot to ready |
|---|---:|---:|---:|---:|---:|---:|
| `EMULATION` | 305,666 | 1.17 | 31,597 | 1,027 | 279 | 168 s |
| `triton_unfused` | 448,702 | 1.71 | 31,327 | 1,297 | 180 | 399 s |

Memory columns are per run, not per depth (`MEASURED`, sampled once per second; free VRAM is 32,624 minus the
peak). Neither run ran out of VRAM: at least
1,027 MiB stayed free, and neither run logged a GPU fault. GTT peaked at 279 and 180 MiB, above the 48 MiB of a 27B
run on the same image the same day, which ran with Chrome and PyCharm closed; the open desktop is one candidate, and
we did not trace it. Boot to ready is the launcher's wait until the server answered; it includes any kernel
compilation that the persistent compile cache did not already hold, which was not recorded per boot, so it is not a
measure of either backend's cost.

## Why it happens: the default backend expands all 256 experts on every step

The mechanism comes from reading the code inside the 1.9.1 image, and the size of the effect from arithmetic on the
model's configuration. Both are predictions. The flag test is consistent with the mechanism, and it showed the size
prediction was too low (see "Prediction, then test").

**Which setups land on `EMULATION`.** The checkpoint asks for MXFP4 weights *and* MXFP4 activations. vLLM's MXFP4 MoE
selector first lists backends that match that activation format, with `EMULATION` among them, and only then backends
that run BF16 activations. The two native MXFP4×MXFP4 backends ahead of it (AMD's AITER and CUTLASS) are gated to
other GPUs (gfx950 and CUDA), so on gfx1201 `EMULATION` is chosen before any BF16-activation backend is considered.
The server log says so: `Using 'EMULATION' Mxfp4 MoE backend` and `This will dequantize weights on the fly`. A
checkpoint with other weight formats, or a GPU where a native backend passes its device check, takes another path;
the log line settles it for any setup.

**What `EMULATION` does per step.** For each of the 40 layers, on every forward pass, it dequantizes the gate-up and
down projections of all 256 experts to a temporary BF16 copy, runs the standard Triton fused-MoE kernel on that copy,
and keeps nothing between calls. The copy is transient and made one layer at a time, so it never needs 96 GB of
memory at once; it needs 96 GB of memory *traffic* per step. The cost depends on the total number of experts, not on
how many a token uses, and not on context depth.

**The arithmetic** (`INFERRED` from the model's `config.json`: hidden size 2048, expert width 512, 256 experts, 40
layers):

| Item per forward pass | Estimate |
|---|---:|
| BF16 bytes written by the dequantization, 40 layers (1.61 GB per layer) | 64.4 GB |
| Packed 4-bit weights and scales read by it | ~17.1 GB |
| BF16 expert bytes read by the expert GEMM: the 8 tokens checked per step (1 + 7 drafted) touch about 57 of 256 experts per layer, 22%, if routing were independent | ~14.5 GB |
| **Total** | **~96 GB** |
| Time at 640 GB/s memory bandwidth (`CLAIMED`, press listings), at 100% efficiency | ~150 ms |
| Measured step time at 10k (`INFERRED` from measured rates and counters) | ~173 ms |

(The ~14.5 GB is the diagnosis report's figure; 57.4 of 256 experts × 64.4 GB gives 14.4 GB, a rounding
difference that leaves the ~96 GB total unchanged.) The estimate sits below the observed step, as a bandwidth floor
at full efficiency should, and close to it; that is consistent with the explanation, not proof of it. If the
expansion ran at full bandwidth, the ~23 ms left over would be close to the whole step with the flag (~27 ms); that
is arithmetic on estimates (`INFERRED`), not a profile. Two corollaries held: decode stayed flat with depth
(15.4–16.6 tok/s), and prefill stayed fast (5,739 tok/s at 10k), because the same fixed cost is spread over thousands
of prompt tokens per forward pass.

![Paired horizontal bars, three rows for 10k, 50k and 100k. Default backend steps of about 173, 187 and 182 milliseconds, with a line at 150 across all rows marking the estimated expansion floor; triton_unfused steps of about 27, 32 and 44 milliseconds.](img/F4.svg)

> **Figure F4.** Estimated time per decode step for each backend at 10k, 50k and 100k (`INFERRED`: tokens per step
> from the server's counters ÷ measured mean decode rate; one run-wide tokens-per-step value per backend, applied to
> all three depths). A thin line at ~150 ms marks the bandwidth floor of the expert expansion at 640 GB/s and full
> efficiency (an estimate, not a profile, `INFERRED`); it crosses all three `EMULATION` bars because the expansion is
> paid once per forward pass at every depth. The default backend's step is flat with depth, as a fixed per-pass cost
> would be; with the flag, the remaining step grows with context.

**Why the flag helps.** `triton_unfused` is vLLM's unfused Triton MoE backend. It passes the device check on RDNA
cards and accepts this model's SiLU activation, but it does not take MXFP4 activations, so vLLM falls back to BF16
activations with it. The log line reads: `No Mxfp4 MoE backend supports activation=QuantKey(u8,...) for the deployment
configuration. Falling back to 'TRITON_UNFUSED' with BF16 activations.` Our reading is that it works from the 4-bit
weights of the experts a step actually routes to instead of expanding all of them first (`INFERRED`; we did not
profile it). The 4.2× at 100k against 6.6× at 10k fits that picture: once the fixed dequantization cost is gone, work
that grows with context becomes a visible share of each step (step time ~27 ms at 10k, ~44 ms at 100k, both
`INFERRED`).

**Prediction, then test.** The diagnosis report proposed this exact flag as its first experiment and predicted a step
time of 40–60 ms and decode of 40–80 tok/s. The test gave about 27 ms and 110.2 tok/s at 10k. The direction was right;
the size was underestimated.

## A correction to our own verdict: a different 35B did reach ~200 tok/s on this card at 10k and 50k

This section corrects our own earlier written conclusion, as it happened on 2026-11-04. The ~200 tok/s figure was the
owner's target (`CLAIMED`: a stated goal, not a measurement): roughly twice the decode of the dense 27B we ran on the same image. We do not quote that 27B figure
here, because three of our reports disagree on it. It is a goal, not a limit: it marks where we meant to stop
optimising, and nothing in this article measures how fast this card can decode a 35B at best.

At 16:30 our diagnosis report concluded that "200 t/s is not demonstrated for any 35B on this card" and put a
realistic target at 110–170 tok/s. At 17:02 a follow-up report, written after the flag test, answered "does an
alternative have a big chance of ~200 t/s?" with "no candidate found". Its step time was itself wrong: it used about
37 ms per step at 10k, corrected at 17:46 to about 27 ms. Even at 27 ms, 200 tok/s needs about 5.4 tokens per step
against the 2.95 measured here (`INFERRED`), so this model on this engine, with the settings we ran, did not get
there. That is where we stopped, not a proven limit: the diagnosis report ranked further experiments after the flag (a
different checkpoint format, a sweep of drafters and draft lengths), and we did not run them once another setup had
reached the target.

A run started at 17:30 overturned the wider verdict, and the correction was written at 17:46.
`keptn/ornith-1.5-35b-a3b-w4a8`, a different 35B-A3B model, served by native Radiance 1.16.0 with the model's own
multi-token-prediction head proposing 3 tokens per step, decoded at **219.8, 205.0 and 174.5 tok/s** at 10k, 50k and
100k on the same card, the same 210 W cap and the same probe (mean of 3 requests per depth): above the target at 10k
and 50k, below it at 100k. Its prefill was 13,059,
8,029 and 5,301 tok/s. These rates are `INFERRED`: we computed them from the measured times of each request, on the
client clock, exactly as for the vLLM runs (decode: (generated tokens − 1) ÷ (total time − time to first token);
prefill: prompt tokens ÷ time to first token), because the rate fields this probe stored for Radiance hold the
engine's own server-side timing instead (Appendix B). Figure F5 carries the same tag.

The conclusion for Qwen on Sly held; the search had missed a candidate. The 17:02 report's row for native Radiance
covered only a Qwen3.6 FP8 file that does not fit on one card, and missed the Ornith 1.5 w4a8 entry in Radiance's own
model list, which ships an official single-card configuration. The 17:02 report now carries a dated correction to
that effect; the same correction changed its step time from 37 to 27 ms.

What this does **not** show: that Radiance beats vLLM on the same model. Model, engine, weight format and activation
precision all change together between these runs, and this data cannot separate them. Coding quality of the Ornith
model is untested as well.

![Ornith-1.5-35B-A3B w4a8 on native Radiance 1.16.0: dot plot of nine requests at 10k, 50k and 100k tokens of context, on an axis from 140 to 240, with mean ticks at 219.8, 205.0 and 174.5 tokens per second and a line at the 200 tokens-per-second target.](img/F5.svg)

> **Figure F5.** Ornith-1.5-35B-A3B w4a8 on native Radiance 1.16.0, with the model's own multi-token-prediction head
> proposing 3 tokens per step. Each dot is one request, the tick is the mean of 3 (219.8, 205.0, 174.5 tok/s). The rates
> are computed from each request's measured times on the client clock, as for the vLLM runs: (generated tokens − 1) ÷
> (total time − time to first token); hence the `INFERRED` tag and the hollow dots (each request is listed in
> Appendix A). The vertical line at 200 is our ~200 tok/s target (`CLAIMED`), the goal at which we meant to stop optimising, not
> a limit of the card; our earlier reports had judged it unlikely for a 35B here. The axis runs from 140 to 240 tok/s,
> not from zero, so the spread between requests is visible; its scale is not that of Figure F1. Model, engine, weight
> format, activations and drafter all differ from Figure F1: not a comparison with its bars.

## Where the flag loses or does nothing

- **Prefill.** 13.7–21.5% slower at every depth measured (`INFERRED`), and time to first token longer at every depth
  (1.77 → 2.05 s at 10k, 26.63 → 30.85 s at 100k). For very short replies to long cold prompts (under about 88
  tokens at 100k, `INFERRED`) the flag loses on total time.
- **Long cold prompts.** At 100k, a request with a 256-token reply was only 1.2× faster in total (43.1 → 34.7 s).
- **Arithmetic precision.** The checkpoint was quantized for MXFP4 activations; with this flag the experts run BF16
  activations. That is not the arithmetic the model was calibrated for, and its effect on output is unmeasured.
- **The ~200 tok/s target.** Not reached with this model on this engine; the best we measured was 110.2 tok/s at
  10k. We stopped tuning this combination there, so that is a measurement, not its limit.
- **Multi-token prediction.** On a related checkpoint (Ornith 1.5 MXFP4, whose prediction head's experts are
  unquantized BF16), vLLM refused to load the head with this backend (`not supported for unquantized MoE`), and two
  other backends refused it as well (`triton`: no SiLU support; `aiter`: device not supported), three boots in all.
  On the Qwen checkpoint we did not try it. Separately, vLLM's source carries the comment "TRITON_UNFUSED has bug with
  MTP support" on its non-ROCm selection lists; our load failure is a different error and is not evidence for that
  bug.
- **Endorsement.** No AMD or vLLM document we found recommends this backend for RDNA4. A community model card for
  `Capicua25x/Ornith-1.5-35B-A3B-MXFP4-Quark-RDNA4` does, and warns that the default falls back to emulation on gfx12
  (`CLAIMED`). The launcher profile we use still defaults to `EMULATION`; the flag is passed explicitly.

## Other defaults that cost us, and one setting that bought nothing

Scoped to what we measured; each item comes from its own run, named in the table.

| Default or setting | What we measured | Where it applies | Provenance |
|---|---|---|---|
| vLLM's MXFP4 MoE backend selection | `EMULATION` held this 35B-A3B at 15.4–16.6 tok/s decode; `triton_unfused` gave 67.3–110.2 | Sly 1.9.1 (vLLM 0.32.0), `amd/Qwen3.5-35B-A3B-MXFP4`, gfx1201 | `MEASURED`, this article |
| fp8 KV cache on a hybrid-attention model | The KV pool was identical to the last digit with and without fp8 KV: 65,381 tokens (window 36,864) and 138,416 tokens (window 114,688), in two controlled pairs | `RedHatAI/Qwen3.8-27B-INT4`, image `stilldeadcode/vllm-radiance:0.9.3` (vLLM 0.27.1), 2026-09-12; not tested on the 35B | `MEASURED`, boot logs; mechanism `INFERRED` |
| Native Radiance's VRAM headroom, `--gpu-headroom-mib` 96 by default | 232.52 MiB free at load, 113 MiB free at peak (32,511 of 32,624 MiB used); Chrome and then GNOME Shell crashed about 7 minutes after the probe ended, with the server idle | `stilldeadcode/radiance:1.16.0`, Ornith 1.5 w4a8, 2026-11-04 | values `MEASURED`; VRAM as the cause `INFERRED` |

**fp8 KV.** Halving the bytes per attention token should grow the KV pool. On the 27B hybrid model (48 of 64 layers
are linear-attention "Gated DeltaNet" layers that keep a fixed-size state instead of a growing cache), it changed
nothing: same pool, same attention block size. Our reading (`INFERRED`, consistent with the logged block sizes): vLLM
raises the attention block size until an attention page is at least as large as a linear-attention state page, so the
state page sets the block size and halving attention bytes only adds padding. The 35B in this article is also a
hybrid (30 linear-attention and 10 full-attention layers) and ran with fp8 KV; we did not measure it without.

**Radiance's headroom.** The default leaves almost nothing for the desktop on a card that also drives one. The crash
reports and kernel log were not readable from the account that ran the test, so a system-memory cause is not formally
excluded (about 9.6 GiB of RAM was available after the probe); the container was not killed for running out of
memory. The probe rows finished before the crash and are kept. Passing `--gpu-headroom-mib 2048` should shrink only
the KV cache, from 11.37 GiB to about 9.5 GiB (`INFERRED`); its effect on speed is unmeasured.

## What we have not proven, and what each gap changes

- **Correctness of `triton_unfused` output.** Only a sanity prompt was run ("What is 17*23? Then write a one-line
  Python function that reverses a string."). The reasoning reached 391 and `s[::-1]`, but the reply hit its 300-token
  limit while still thinking, so no final answer or tool call was seen. *What it changes:* this is a speed result. The
  check we intend before recommending the flag for real work is a greedy token-agreement comparison between the two
  backends on the same prompts, or a few graded coding tasks per backend. [OWNER: run it before publishing, or keep
  this paragraph and the first-screen line as they are.]
- **Only with a drafter.** Both quoted runs used the DFlash drafter, so every step checked 8 tokens. Our own
  no-drafter runs ran without a captured graph and cannot answer what the flag does without one. *What it changes:*
  for a plain one-token-per-step setup the size of the gain is unknown from our data. The only outside indication is
  a community model card for a related checkpoint on two R9700s, about 22 tok/s on the emulation backend and 60.5
  tok/s without a drafter on `triton_unfused` (`CLAIMED`, Appendix C), which points the same way.
- **One request at a time.** Every request ran alone. *What it changes:* `EMULATION`'s cost is per forward pass, so
  with several requests batched into one pass it is shared, and the decode gap should narrow while the prefill
  penalty stays (`INFERRED`, untested). A multi-user server should measure at its own concurrency before setting the
  flag.
- **Three depths.** Our rule for depth claims needs at least four depths for a fitted curve, so no exponent is printed
  and nothing is projected past 100k. *What a fourth depth would add:* a fit, and an answer to whether
  `triton_unfused` decode keeps falling past 100k (it fell from 110.2 to 67.3 between 10k and 100k while `EMULATION`
  stayed flat), which decides how much of the gain survives in a 200k-token session.
- **Short replies.** Each request generated 256 tokens. *What it changes:* with longer replies, generation is a larger
  share of each request, so the total-time gain would sit closer to the decode ratio than the 1.2–3.9× measured here
  (`INFERRED`, not measured).
- **Cold prompts, not a growing conversation.** Each prompt was read from scratch. In a real agent session most of
  the context is cached from earlier turns and only the new part is read. *What it changes:* the prefill penalty
  would apply to the new tokens of each turn, not the whole context (`INFERRED`); prefix reuse with this backend is
  untested.
- **Three requests per depth, one boot per backend.** Two cells have wide spreads (above). *What it changes:* the
  6.6× and 4.2× are ratios of means of 3; per-request values are printed so the spread can be judged.
- **One model, one image, one card, MXFP4 only.** The selection logic was read in this image's vLLM 0.32.0, for a
  checkpoint with MXFP4 weights and activations. *What it changes:* whether another vLLM build, another checkpoint or
  another GPU lands on `EMULATION` must be checked in its own log; the diagnostic line is in the Recommendation.
- **A shared desktop.** Chrome and PyCharm were open during both runs. *What we checked:* at least 1,027 MiB of VRAM
  stayed free throughout and no GPU fault lines were logged. GTT peaked at 279 MiB (`EMULATION`) and 180 MiB, above
  the 48 MiB of a 27B run on the same image the same day, which ran with Chrome and PyCharm closed; the open desktop
  is one candidate, and we did not trace it.

## Recommendation

On a 32 GB RDNA4 card with Sly 1.9.1 (vLLM 0.32.0) and `amd/Qwen3.5-35B-A3B-MXFP4`, with a DFlash drafter, one
request at a time, 10k–100k-token prompts:

1. **Check which MoE backend you got.** Search the server log for `Using 'EMULATION' Mxfp4 MoE backend`. If it is
   there, decode is paying for the dequantization of every expert on every step.
2. **If your replies are longer than about 90 tokens, set `--moe-backend triton_unfused`.** On this setup expect
   decode of 110.2 instead of 16.6 tok/s at 10k and 67.3 instead of 15.8 at 100k, 13.7–21.5% slower prefill
   (`INFERRED`) and a larger KV pool. Below about 7 tokens at 10k and 88 tokens at 100k the prefill cost outweighs the
   decode gain on a cold prompt (`INFERRED`).
3. **Before trusting it for real work, check its output** against `EMULATION` on your own prompts: the activations
   change from the checkpoint's 4-bit format to BF16.
4. **If you serve several users at once, measure at your concurrency first;** the gap should narrow there and we did
   not test it.
5. **Do not count on ~200 tok/s from this combination as we ran it.** The best we measured with it was 110.2 tok/s
   at 10k, and we stopped tuning it there; further tuning is untested either way. On this card only a different model
   on a different engine reached the target: 219.8 and 205.0 tok/s at 10k and 50k, 174.5 at 100k (`INFERRED`, client
   clock; Ornith 1.5 w4a8 on native Radiance 1.16.0), and its coding quality is also untested. If you try
   native Radiance on a card that also drives your desktop, raise `--gpu-headroom-mib` above its default of 96.

## Reproduce

The repository is private for now. Everything needed to rerun or check the result, apart from host-specific container
plumbing, is in this article: the stack line above, the recorded command line and engine flags in Appendix B, the probe command in Appendix B, and every request's
values with its row label in Appendix A. Rows live in campaign `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`,
files `results/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-k7/results.jsonl` and
`.../dflash-unfused/results.jsonl`, and will be linked when the repository is public.

How we measure, and the rules every number here follows: [METHOD-ARTICLE-LINK]. Next in this series: a random GPU
memory fault that the server's health check never saw, and the one environment variable that fixed it.

## Corrections

None to this article yet. The section "A correction to our own verdict" records corrections to our own earlier
report, made on 2026-11-04, before this article was written.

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
(26.9%); `triton_unfused` 888 draft steps, 6,216 drafted, 1,734 accepted (27.9%), 482,494 prompt tokens, 0 cached.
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

All `CLAIMED` unless tagged; different setups, not comparable one-to-one with ours.

- `Capicua25x/Ornith-1.5-35B-A3B-MXFP4-Quark-RDNA4` model card: on two R9700s, about 22 tok/s on the emulation
  backend, and 92.5 tok/s with a DFlash drafter and 60.5 tok/s without one on `triton_unfused`, short prompts, one
  client. The same pattern as ours on a different checkpoint and two cards.
- `keptn/ornith-1.5-35b-a3b-w4a8` model card: 228.8 tok/s decode on one card and 10,323 tok/s prefill at 24k, median,
  R9700 at 215 W, Radiance 1.8.1 plus a pull request. Our 219.8 tok/s at 10k (`INFERRED`, client clock, the Ornith
  run of this article) is close.
- vLLM issue #49446 and pull request #54202 concern `triton_unfused` together with multi-token prediction; both were
  open as of our 2026-11-04 report.

## Appendix D — terms

- **MoE (mixture of experts):** layers made of many small feed-forward "experts", of which a router picks a few per
  token (here 8 of 256).
- **MXFP4:** a 4-bit floating-point format in which each block of 32 values shares one 8-bit scale.
- **Backend (MoE backend):** the kernel family vLLM uses to run the expert layers; chosen automatically unless
  `--moe-backend` names one.
- **Decode / prefill:** generating new tokens one step at a time / reading the prompt in large batches.
- **Speculative decoding, drafter, DFlash:** a cheap model proposes several tokens, the main model checks them in one
  pass and keeps the ones it agrees with. DFlash is the drafter family used here.
- **MTP (multi-token prediction):** a small prediction head built into the model that drafts tokens itself.
- **Cactus δ:** Sly's option to accept draft tokens more loosely than standard speculative decoding; δ 0 means off.
- **CUDA graph:** a recorded sequence of GPU kernel launches replayed as one, which removes per-launch overhead (the
  name is kept on AMD GPUs).
- **Hybrid model:** most layers keep a fixed-size linear-attention state; a minority keep a normal growing KV cache.
- **GTT:** system memory the GPU can map; use above the idle baseline signals VRAM pressure.

---

*Provenance.* Campaign `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly` (runs 2026-11-04 15:57 and 17:30) and
its write-up of 2026-11-04 17:46; diagnosis and follow-up research reports of 2026-11-04 16:30 and 17:02; fp8 KV
boot matrix of 2026-09-12. Engine image `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (vLLM 0.32.0).
