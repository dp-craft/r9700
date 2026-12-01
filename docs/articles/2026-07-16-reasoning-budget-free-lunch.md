# The Free Lunch Hiding in Every Reasoning Model's Default Settings

> **Correction & Update (2026-12-01):** Original July 2026 text is preserved below. Readers should apply these verified corrections and subsequent depth measurements:
> - **Shallow-only scope & depth follow-up (headline, intro, "How to apply it", "What we haven't proven yet"):** The "free lunch" result holds on shallow ~50–100 token prompts (`reps=1`). In subsequent long-context measurements (forthcoming depth follow-up), at **64k** tokens dense `Qwen3.6-27B` scored **68 / 75 / 79** TS% at budgets `1024 / 2048 / 4096` (`1024` trails `4096` by **11 pts**), and at **128k** scored **68 / 73 / 73** (`MEASURED`, `reps=2`, [`2026-07-13-1657-27b-quality-at-depth-detailed.md`](../findings/quality/2026-07-13-1657-27b-quality-at-depth-detailed.md)). At **~132.9k** tokens, expanding `27B` from `4096 → 16384` moved TS% by **+0.3 pts** (`t=0.37`, ns) for **+60 s** per reply (`156.9 → 216.7 s`), whereas **`Qwen3.6-35B-A3B`** gained **+4.3 pts** from unrounded cell means (`73.3 → 77.5`, `t=+5.45`; source table reports paired `rb4096 − rb16384 = −4.3, t=−5.45`, `MEASURED`, `5 tasks × 3 reps`, [`2026-07-14-0000-hardest-tasks-27b-vs-35b.md`](../findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md)). The cross-model generalization ("any Qwen3.6-class or DeepSeek-style model should show the same shape") and the `2048` depth-safe default are **`INFERRED`** and overtaken by these measurements.
> - **Uncapped runaway rate (intro, "The finding", "What we haven't proven yet"):** `"Every uncapped config carries a 7.1% runaway rate"` and `"consistent across all three uncapped cells we ran"` contradict row `jr-rb0` (`0%`) in the table below. The **7.1%** runaway rate occurred on the three uncapped **MTP-on** cells (`un-nmax5`, `un-pmin075`, `un-pmin05`; `unsloth/Qwen3.6-27B-MTP-GGUF`, file `Qwen3.6-27B-MTP-Q4_K_M.gguf`), whereas the uncapped **MTP-off** cell (`jr-rb0`; `Jackrong/Qwopus3.6-27B-v1-preview-GGUF`, file `Qwopus3.6-27B-v1-preview-Q4_K_M.gguf`) showed **0%**, and every capped cell showed **0%** (`MEASURED`, [`2026-07-13-1138-27b-quality-tuning.md`](../findings/quality/2026-07-13-1138-27b-quality-tuning.md)). At `n=1`, the data cannot separate "uncapped" from "uncapped with MTP on" (`INFERRED`).
> - **Two different checkpoints ("Why this isn't AMD-specific", table note):** `jr-*` is `Jackrong/Qwopus3.6-27B-v1-preview-GGUF` (`MTP off`) and `un-*` is `unsloth/Qwen3.6-27B-MTP-GGUF` (`MTP on`) — two different checkpoints, not two builds of one model (`campaigns/quality/2026-07-13-1138-27b-quality-tuning/configs.jsonl`). Every `jr-*` number (`rb0` 1,736 vs `rb2048` 1,262 think tokens, 0% uncapped runaway, 30.9 tok/s decode) belongs to Qwopus, so the MTP on/off contrast is confounded with checkpoint weights.
> - **`"40–55%"` cut, judge curve & provenance footer:** `"40–55%"` is **`INFERRED`** across rows and does not match any single clean comparison (`MEASURED` rows in `27b-quality-tuning.md`): on Qwopus (`jr-rb1024` vs `jr-rb0`), total tokens dropped **−42%** (`2,302 → 1,327`) and `ttfa` **−56%** (`56.9 → 24.9 s`); on unsloth (`un-rb1024` vs uncapped `un-nmax5`/`un-pmin075`/`un-pmin05`), total tokens dropped **−54% to −62%** (`3,456/4,226/4,238 → 1,597`) and `ttfa` **−59% to −73%** (`38.1/58.0/51.6 → 15.5 s`), confounded by changed draft flags. On judge scores (`reps=1`, 3 judged tasks), scores rise from `512 → 1024` and then stay within ~0.3 pts noise; on Qwopus, uncapped `jr-rb0` (`4.61`) scored *above* `jr-rb1024` (`4.56`) and `jr-rb2048` (`4.28`). The provenance footer at the bottom should therefore note that `"40–55%"`, the cross-model generalization, and the `2048` default are `INFERRED`, not `MEASURED`.
> - **Table completeness ("The finding"):** All rows are `reps=1` (`n=1`). The table omits the fourth uncapped row **`un-pmin05`** (`--spec-draft-p-min 0.5`, uncapped `∞`, think **3,746**, decode **66.5** tok/s, `ttfa` **51.6** s, det **100%**, judge **3.17/5**, runaway **7.1%**, `MEASURED`). The displayed uncapped MTP-on rows used non-default draft flags (`un-nmax5`: `--spec-draft-n-max 5`; `un-pmin075`: `--spec-draft-p-min 0.75`).
> - **`--reasoning-budget 0`, sampling, tasks, chart & path:**
>   - `--reasoning-budget 0 = uncapped` is **`OPEN`**, not settled: `llama.cpp` `b9950` (`961e4b26a`) `--help` documents `0` as `"immediate end"` (`-1` for unrestricted), and the observation rests on one `n=1` Qwopus cell (`jr-rb0`, 1,736 think tokens, which was the highest among Qwopus cells only — uncapped MTP-on cells reached 2,957, 3,690, and 3,746).
>   - `min_p 0` was **not sent** during capture (`run_capture.sh` passed only `temp 0.6`, `top_p 0.95`, `top_k 20`), so the server default applied (`0.05` per `bench/quality/capture.py:140`, `CLAIMED`; `MEASURED` in `/props`).
>   - Task set: 14 hard reasoning and coding tasks (11 auto-graded, 3 judge-scored), not 14 agentic-coding tasks.
>   - Hero chart: `reps=1`, `llama.cpp` Vulkan `b9950`, Qwopus (`jr-*`) and unsloth (`un-*`); `∞` on Qwopus is `--reasoning-budget 0` (open reading above).
>   - Local model path: `/home/dev/models/gguf/Qwen3.6-27B-MTP-Q4_K_M.gguf` was machine-local (HF repo: `unsloth/Qwen3.6-27B-MTP-GGUF`, file `Qwen3.6-27B-MTP-Q4_K_M.gguf`).

Reasoning models think by default, and most of that thinking is waste. On Qwen3.6-27B we
capped the thinking budget and cut tokens and latency **40-55%** with **zero loss in verified
accuracy** — and runaway generations (the model thinking forever and never answering) dropped
from 7.1% to **0%**. If you're running a Qwen3/DeepSeek-style thinking model and haven't touched
`--reasoning-budget`, you're paying for tokens nobody reads.

## Why this isn't AMD-specific

We measured this on an AMD Radeon AI PRO R9700 (RDNA4, gfx1201, 32 GB) running llama.cpp's
Vulkan backend (build b9950), because that's the box we have. But nothing about the finding is
hardware-specific — it's a property of how thinking-mode sampling works: the model generates a
chain-of-thought block, and by default nothing tells it when to stop except the model's own
judgment (or the context window). `--reasoning-budget` is llama.cpp's hard cap on that block —
once the budget is hit, the model is forced to answer. Any Qwen3.6-class or DeepSeek-style
reasoning model exposing this knob should show the same shape of curve.

The full setup: Qwen3.6-27B (dense, Q4_K_M), two GGUF builds — one with MTP (multi-token
prediction / speculative decode) on, one off — CTX 32768, KV cache f16, single-stream. 14 hard
agentic-coding tasks (11 deterministic auto-graded, 3 open-ended scored by a blind LLM judge,
seed 42, reps=1). Sampling per the Qwen3.6 model card: temperature 0.6, top_p 0.95, top_k 20,
min_p 0 (**CLAIMED**, not measured).

## The finding

Deterministic accuracy sits at **100%** at every capped budget we tested (512, 1024, 2048),
on both model builds. Capping the budget costs nothing on the tasks that have a verifiable
answer. What it buys back is tokens, latency, and — critically — an end to runaway generations.

| Config | budget | think tok | decode tok/s | ttfa (s) | det % | judge /5 | runaway % |
|---|---:|---:|---:|---:|---:|---:|---:|
| un-rb512 | 512 | 511 | 69.8 | 8.1 | 100 | 4.17 | 0 |
| un-rb1024 | 1024 | 1023 | 70.3 | 15.5 | 100 | **4.83** | 0 |
| un-rb2048 | 2048 | 1872 | 69.9 | 27.9 | 100 | 4.67 | 0 |
| jr-rb0 (uncapped) | ∞ | 1736 | 30.9 | 56.9 | 100 | 4.61 | 0 |
| un-nmax5 (uncapped) | ∞ | 2957 | 71.3 | 38.1 | 91 | 4.33 | **7.1** |
| un-pmin075 (uncapped) | ∞ | 3690 | 60.7 | 58.0 | 91 | 4.00 | **7.1** |

(`un-*` = unsloth build, MTP on; `jr-*` = jackrong build, MTP off. Full 10-row table in the
source campaign.)

Two things jump out. First, the open-ended judge score isn't a slope, it's a plateau: it rises
from 512 to 1024, then flattens and dips from 1024 through 2048 and uncapped. The best
open-ended score we measured, **4.83/5**, came from the *cheapest* capped budget that clears the
plateau (1024), not the most generous one. Second — and this is the counter-intuitive part —
**every uncapped config carries a 7.1% runaway rate** (1 of 14 tasks burns through the 8192-token
generation cap still thinking, never emits an answer). Every capped config, including the
smallest cap we tried, shows **0%**. The runaway isn't a model-quality problem you tune away with
better speculative-decode settings — it's a direct consequence of not having a cap at all.

Which leads to the gotcha worth flagging before anyone reaches for `--reasoning-budget 0`
expecting "no thinking mode": on this build, `0` doesn't mean off, it means *uncapped*. The
jackrong build's `rb0` run produced **1736** thinking tokens — more than its own `rb2048` run
(1262 tokens). The budget values that actually cap generation are monotone and well-behaved
(512 → 1024 → 2048), but `0` isn't a smaller cap, it's the absence of one. If you want a model
to skip thinking entirely, that's a different control — a chat-template `/no_think` switch or a
small nonzero cap — not `--reasoning-budget 0`.

<!-- Hero chart embed below; LinkedIn does not render SVG, export to PNG before posting there. -->
![Reasoning budget sweep: judge quality flattens while cost and latency keep climbing with the cap](../../campaigns/quality/2026-07-13-1138-27b-quality-tuning/results/charts/reasoning_budget_sweep.svg)

## How to apply it

```bash
MODEL=/home/dev/models/gguf/Qwen3.6-27B-MTP-Q4_K_M.gguf BACKEND=vulkan PORT=8081 \
CTX=32768 NP=1 UB=2048 B=4096 FA=on KV=f16 MTP=1 \
EXTRA_ARGS="--reasoning-budget 1024" bash stack/serve/llamacpp/serve_llamacpp.sh start
# client sampling: temperature 0.6, top_p 0.95, top_k 20, min_p 0
```

On these (shallow-prompt) tasks, **1024** is the cheapest point on the safe plateau: 100%
deterministic accuracy, top-band judge quality, 0% runaway, ~70 tok/s decode, ttfa ~15 s. If
you're deploying against real 10-50K-token agentic context rather than our ~50-100-token test
prompts, use **2048** as the depth-safe default — still fully capped, still 0% runaway in our
data, with more headroom for tasks that genuinely need to reason longer. Drop to 1024 only once
a depth-matched follow-up confirms it still holds.

## What we haven't proven yet

This is reps=1 data, so the fine ranking inside the plateau (1024 vs 2048, a judge-score gap of
a few tenths) is within noise — don't read this as "1024 is the proven quality peak." What *is*
robust across the data: 100% deterministic accuracy holds across the entire capped plateau (an
11-task signal, not a fluke), the drop at 512 is real (~0.6 judge points down on both builds),
and the uncapped runaway rate is consistent across all three uncapped cells we ran.

The bigger gap: every task in this campaign used a ~50-100 token prompt. The real target for
agentic coding is 10-50K tokens of context (system rules, file contents, prior turns), and the
optimal budget, instruction-following behavior, and KV-cache-quantization tradeoffs are all
untested at that depth. That's the next phase, not a settled question.

## Close

If your reasoning model's default is "let it think as long as it wants," you're leaving latency
and runaway risk on the table for free. Cap it, watch accuracy hold, and move on to the questions
that actually need more testing — like what happens at real context depth.

---
*Provenance: all performance/quality numbers are MEASURED on the R9700 (RDNA4, gfx1201) with
llama.cpp Vulkan b9950. Recommended sampling values are CLAIMED from the Qwen3.6 model card.
reps=1; blind LLM-judge on the open-ended tasks.*
