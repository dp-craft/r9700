# A 27B coding model, one AMD card, and the setting that gives you 2.25x for free

> **Corrections (2026-12-01):** Published 2026-07-16 on the July stack (`llama.cpp` Vulkan `b9950`, kernel `6.17`, `ROCm 7.x`; the test box now runs `ROCm 10.1`, kernel `7.0.0-38-generic`, and `llama.cpp b11448`, not re-measured here). Key updates: (1) **"2.25x" (`70.3` vs `31.1` tok/s, `INFERRED` ratio at `reps=1`) compares two different fine-tunes**, not two builds of one model (`unsloth/Qwen3.6-27B-MTP-GGUF` vs `Jackrong/Qwopus3.6-27B-v1-preview-GGUF`; same-file MTP on/off at 32K is **2.0x**, `INFERRED` ratio of `MEASURED` `27.8 → 55.2` tok/s); (2) MTP carries **no task-accuracy cost** here, but is **not output-preserving** (35B MoE diverges at fixed seed, `n=1`; 27B untested at temp `0.6`) and on `Qwen3.6-35B-A3B` costs net wall time at `200K` for short replies and lowers 4-stream decode by **8–15%**; (3) **VRAM** peaks are `18,707–18,718 MiB` (**18.3 GiB**) MTP-off and `20,321–20,652 MiB` (**19.8–20.2 GiB**) MTP-on (`18.7` / `20.7` / `~20.3 GiB` were MiB values with a shifted decimal); (4) **"100% task accuracy"** covers the **11 deterministic tasks** (`3` open-ended tasks are judge-scored; `un-nmax5` and `un-pmin075` scored `91%`); (5) the **7.1%** runaway rate occurred on the three uncapped **MTP-on** cells (`un-nmax5`, `un-pmin075`, `un-pmin05`), while the uncapped **MTP-off** cell (`jr-rb0`, Qwopus) showed **0%**; (6) the `2048` depth-safe recommendation is superseded by the forthcoming depth follow-up (64k/128k/132.9k). See inline notes and [Corrections (2026-12-01)](#corrections-2026-12-01).

Local inference on a dense 27B coding model doesn't require an NVIDIA card or a
multi-GPU rig. On a single 32 GB AMD Radeon AI PRO R9700 (RDNA4) we ran Qwen3.6-27B
(Q4_K_M) through llama.cpp's Vulkan backend and found a build combination that
delivers 70 tok/s decode at 100% task accuracy, with more than half the card's VRAM
still free. The lever that gets you there costs nothing: it's a build choice (MTP),
not a quality trade-off.

> **CORRECTED (2026-12-01):** `"2.25x"` compares two different checkpoints (`unsloth/Qwen3.6-27B-MTP` vs `Jackrong/Qwopus3.6-27B-v1-preview`; same-file MTP on/off is `2.0x` at 32K), `"100% task accuracy"` covers the 11 deterministic tasks only, and MTP is not output-preserving or universally free (see [Corrections (2026-12-01)](#corrections-2026-12-01)).

## The box

- GPU: AMD Radeon AI PRO R9700 -- RDNA4, gfx1201, 32 GB (~31.86 GiB usable)
- Stack: ROCm 7.x, `HSA_OVERRIDE_GFX_VERSION=12.0.1`, Ubuntu 24.04, kernel 6.17
- Runtime: llama.cpp, Vulkan backend, build b9950
- Model: Qwen3.6-27B, Q4_K_M (dense, not MoE)
- Substrate: KV cache f16, `-ub 2048 -b 4096 -fa on`, context 32768, single-stream

Nothing exotic. This is a single consumer/workstation-class AMD card with a stock
ROCm 7.x install, running a real dense 27B coding model at usable throughput. The
"AMD can't do local LLM inference seriously" assumption doesn't hold up here.

> **NOTE (2026-12-01):** Measured on `llama.cpp` Vulkan `b9950`, kernel `6.17`, and `ROCm 7.x` as recorded in July 2026; today's box runs `ROCm 10.1`, kernel `7.0.0-38-generic`, and `llama.cpp b11448`, and these runs have not been re-measured there.

## The finding: MTP is a pure win, not a trade-off

We tested two GGUF builds of the same model at the same quant, same context, same
sampling: one with MTP (multi-token prediction -- llama.cpp's on-board speculative
decode, draft tokens generated and verified in the same pass) off, one with it on.
Everything else in the substrate was held fixed.

> **CORRECTED (2026-12-01):** These were two different fine-tune checkpoints (`unsloth/Qwen3.6-27B-MTP-GGUF` `Qwen3.6-27B-MTP-Q4_K_M.gguf` vs `Jackrong/Qwopus3.6-27B-v1-preview-GGUF` `Qwopus3.6-27B-v1-preview-Q4_K_M.gguf`), not two GGUF builds of the same weights. On the same file (`Qwen3.6-27B-MTP-Q4_K_M.gguf`) at 32K context, MTP on vs off is **2.0x** (`INFERRED` ratio of `MEASURED` `27.8 → 55.2` tok/s).

| Build | MTP | reasoning-budget | decode tok/s | det. accuracy | judge score /5 |
|---|---|---:|---:|---:|---:|
| jackrong | off | 1024 | 31.1 | 100% | 4.56 |
| unsloth  | on  | 1024 | **70.3** | 100% | **4.83** |

Same accuracy. Same budget. The MTP build decodes at **2.25x** the speed (70 vs 31
tok/s) and posted the single best judge score across the entire sweep. Across the
matched-budget comparison, MTP on vs off cost zero accuracy, added +0.1 to +0.2 to
the judge score, and added essentially nothing to token count. There is no quality
tax for the speed. That combination -- more speed, equal or better quality, on the
same 27 GiB-class card -- is rare enough to call out on its own.

> **CORRECTED (2026-12-01):** Read the heading and takeaway as **no task-accuracy cost** on this `reps=1` sweep (`2.25x` is an `INFERRED` ratio across two different checkpoints). MTP is **not guaranteed output-preserving**: on `Qwen3.6-35B-A3B` at ctx `4096` with a fixed seed (`42`), MTP off and on emit different text (`MEASURED`, `n=1`; not measured on this 27B at temp `0.6`). On `Qwen3.6-35B-A3B` (not this 27B), MTP also costs net wall time at `200K` for a short 256-token reply (`158.1 → 174.8 s`, `MEASURED` at `200K` in a 3-depth curve) and lowers per-stream decode by **8–15%** at 4 streams (`−8%` on Vulkan/f16: `47.5 → 43.5` tok/s, `MEASURED`).

The cost of turning MTP on: about 1.6 GiB more VRAM for the draft layer and buffers,
and roughly double the GTT host-staging traffic. Against a 32 GB card, both are
trivial. VRAM peaked at 18.7 GiB (MTP off) and 20.7 GiB (MTP on) -- more than 11 GiB
free throughout, no spill to system memory, no thermal throttling (average power
294-299 W across the runs).

> **CORRECTED (2026-12-01):** The source table's peak column is in **MiB**, not GiB: `18,707–18,718 MiB` (**18.3 GiB**) with MTP off (`jr-rb0` `18,711`, peak `jr-rb2048` `18,718`) and `20,321–20,652 MiB` (**19.8–20.2 GiB**) with MTP on (`un-rb1024` `20,321`, peak `un-nmax5` `20,652`). The `~1.6 GiB` (`1,614 MiB`, `INFERRED`) delta also crosses Qwopus vs unsloth; same-file MTP VRAM delta at 32K is `~1.4 GiB` (`21,484 → 22,949 MiB`, `MEASURED`).

![Reasoning-budget sweep: quality holds flat while cost and latency scale with the cap](../../campaigns/quality/2026-07-13-1138-27b-quality-tuning/results/charts/reasoning_budget_sweep.svg)
<!-- LinkedIn does not render inline SVG. Export reasoning_budget_sweep.svg to PNG before posting. -->

## The tuning payoff: cap the thinking budget

MTP buys you speed. `--reasoning-budget` (a hard cap on how many thinking tokens the
model can spend before it must answer) buys you economy, and on this box it was
close to a free lunch: deterministic accuracy stayed at 100% at every capped budget
we tested (512 and up), on both builds. Cutting the budget cut tokens and latency by
40-55% with zero accuracy loss. Uncapped runs, by contrast, showed a 7.1% runaway
rate -- one task in fourteen thinks straight through the 8192-token ceiling and never
answers. Every capped configuration we ran showed 0% runaways.

> **CORRECTED (2026-12-01):** The **7.1%** runaway rate occurred on the **three uncapped MTP-on cells** (`un-nmax5`, `un-pmin075`, `un-pmin05`); the uncapped **MTP-off** cell (`jr-rb0`, Qwopus) showed **0%**, as did all capped cells (`MEASURED`). At `n=1`, the data cannot separate "uncapped" from "uncapped with MTP on".

Quality across the capped range is a plateau, not a slope: it rises from 512 to
1024, then flattens and dips slightly from 1024 through 2048 to uncapped. The best
judge score we measured was at ~1024 tokens (4.83, MTP on).

## How to apply it

```bash
MODEL=/home/dev/models/gguf/Qwen3.6-27B-MTP-Q4_K_M.gguf BACKEND=vulkan PORT=8081 \
CTX=32768 NP=1 UB=2048 B=4096 FA=on KV=f16 MTP=1 \
EXTRA_ARGS="--reasoning-budget 1024" bash stack/serve/llamacpp/serve_llamacpp.sh start
# client sampling: temperature 0.6, top_p 0.95, top_k 20, min_p 0
```

`1024` is the cheapest point on the safe plateau for the shallow tasks we tested:
100% deterministic accuracy, top-band judge quality, 0% runaway, ~70 tok/s decode,
time-to-first-answer ~15 s, ~20.3 GiB VRAM. For real agentic work with 10-50K tokens
of context (system rules, pulled-in code, longer tool chains), use `--reasoning-budget
2048` as the default -- it keeps the same 0% runaway floor with more depth headroom
-- and drop to 1024 only once a depth-specific follow-up confirms the plateau still
holds at that context length.

> **SUPERSEDED / CORRECTED (2026-12-01):** `1024` is a shallow-prompt (`~50–100` token) result only, and `--reasoning-budget 2048` for 10–50K context was `INFERRED`. In the forthcoming depth follow-up (64k/128k/132.9k), 27B TS% was **68 / 75 / 79** at `1024 / 2048 / 4096` at 64k and **68 / 73 / 73** at 128k (`MEASURED`, `reps=2`), and at ~132.9k raising budget **4096 → 16384** moved 27B TS% by **+0.3 pts** (`t=0.37`, `ns`) for **+60 s** per reply (`156.9 → 216.7 s`, `MEASURED`). Also, `~20.3 GiB` is `20,321 MiB` (**19.8 GiB**), the local model path `/home/dev/models/gguf/Qwen3.6-27B-MTP-Q4_K_M.gguf` is gone (HF repo: `unsloth/Qwen3.6-27B-MTP-GGUF`, file `Qwen3.6-27B-MTP-Q4_K_M.gguf`), and `min_p 0` was not sent during this capture (the server default `0.05` applied; `CLAIMED` in `capture.py:140`, `MEASURED` in `/props`).

## What we haven't proven yet

Three honest gaps, worth stating plainly rather than glossing over:

- **reps=1.** The fine-grained ranking inside the plateau (1024 vs 2048, a judge
  delta of a few tenths) is within noise at one repetition per config. What *is*
  robust across the run: 100% deterministic accuracy across the whole capped
  plateau (an 11-task signal), the quality drop at 512, and the uncapped runaway
  rate, which was consistent across all three uncapped cells.

> **CORRECTED (2026-12-01):** Consistent across the **three uncapped MTP-on cells** (`un-nmax5`, `un-pmin075`, `un-pmin05`); the uncapped MTP-off cell (`jr-rb0`, Qwopus) showed **0%** (`MEASURED`).

- **Shallow prompts only.** Every task in this sweep used roughly 50-100 prompt
  tokens. The real target -- 10-50K tokens of agentic context -- is untested, and
  the optimal budget, instruction-following at depth, and whether KV-cache q8_0
  becomes worth the accuracy trade all likely shift once context gets long. This is
  the single biggest open question from this round.

> **NOTE (2026-12-01):** Tested since — see the forthcoming depth follow-up (64k/128k/132.9k) summarized above.

- **10 of 13 planned configs ran.** The three skipped (a temp-1.0 strawman, a
  temp-0.7 cell, and a KV-q8 spot-check) were judged low-value for this pass and
  deliberately left out rather than run for completeness.

## Close

If you've been assuming serious local coding-model inference means an NVIDIA card,
this is a data point against that: a dense 27B model, one 32 GB AMD RDNA4 card, 70
tok/s decode, 100% accuracy on the deterministic suite, and over 11 GiB of VRAM to
spare. The MTP build is the free half of that result. The reasoning-budget cap is
the half you have to choose to take.

> **CORRECTED (2026-12-01):** "100% accuracy" covers the **11 deterministic tasks** on the capped cells (`un-nmax5` and `un-pmin075` scored `91%` at `n=1`); the `70` tok/s MTP build is `unsloth/Qwen3.6-27B-MTP-Q4_K_M`, whereas the `31` tok/s MTP-off comparator is `Qwopus3.6-27B-v1-preview-Q4_K_M`.

## Corrections (2026-12-01)

- **CORRECTED — Two different checkpoints, not two builds of one model (headline, intro, "The finding"):** The **2.25x** decode ratio (`70.3` vs `31.1` tok/s, `INFERRED` ratio of `MEASURED` `reps=1` rows `un-rb1024` and `jr-rb1024` in [`2026-07-13-1138-27b-quality-tuning.md`](../findings/quality/2026-07-13-1138-27b-quality-tuning.md)) compares `unsloth/Qwen3.6-27B-MTP-GGUF` (`Qwen3.6-27B-MTP-Q4_K_M.gguf`) against `Jackrong/Qwopus3.6-27B-v1-preview-GGUF` (`Qwopus3.6-27B-v1-preview-Q4_K_M.gguf`). Same-file MTP on vs off (`Qwen3.6-27B-MTP-Q4_K_M`) at `32K` context is **2.0x** (`INFERRED` ratio of `MEASURED` `27.8 → 55.2` tok/s, [`2026-07-13-0733-27b-serving-substrate.md`](../findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md)).
- **CORRECTED — "Pure win" / "no quality tax" limits ("The finding"):** Read as **no task-accuracy cost** on this sweep (`100%` on the 11 deterministic tasks across capped configs). MTP is **not guaranteed output-preserving**: on `Qwen3.6-35B-A3B` at ctx `4096` and fixed seed `42`, MTP off and on emit different text (`MEASURED`, `n=1`, [`2026-07-16-0927-mtp-sampler-tax.md`](../findings/llamacpp/2026-07-16-0927-mtp-sampler-tax.md)); output preservation was not measured on this 27B at temp `0.6`. On `Qwen3.6-35B-A3B` (not this 27B), MTP also costs net wall time at `200K` for a short 256-token answer (`158.1 → 174.8 s`, `MEASURED` at `200K` in a 3-depth curve, [`2026-07-11-2200-deep-context-35b.md`](../findings/llamacpp/2026-07-11-2200-deep-context-35b.md)) and lowers per-stream decode by **8–15%** at 4 concurrent streams (`−8%` on Vulkan/f16: `47.5 → 43.5` tok/s, `−15%` on ROCm/f16: `44.5 → 38.0` tok/s, `MEASURED`, [`2026-07-11-1844-campaign-combo35b.md`](../findings/llamacpp/2026-07-11-1844-campaign-combo35b.md)).
- **NOTE — Stack of record vs current box ("The box"):** `llama.cpp` Vulkan `b9950`, kernel `6.17`, and `ROCm 7.x` are kept as the July 2026 stack of record; the test machine now runs `ROCm 10.1`, kernel `7.0.0-38-generic`, and `llama.cpp b11448`, and these runs have not been re-measured there.
- **CORRECTED — Peak VRAM in MiB vs GiB ("The finding", "How to apply it"):** `18.7 GiB`, `20.7 GiB`, and `~20.3 GiB` were MiB values with the decimal point shifted (corrected in `2026-07-13-1138-27b-quality-tuning.md` on 2026-11-23). Actual `VRAM@peak MiB` (`MEASURED`): `18,707–18,718 MiB` (**18.3 GiB**) with MTP off (`jr-rb0` `18,711`, peak `jr-rb2048` `18,718`) and `20,321–20,652 MiB` (**19.8–20.2 GiB**) with MTP on (`un-rb1024` `20,321`, peak `un-nmax5` `20,652`).
- **CORRECTED — Uncapped runaway wording ("The tuning payoff", "What we haven't proven yet"):** **7.1%** occurred on the three uncapped **MTP-on** cells (`un-nmax5`, `un-pmin075`, `un-pmin05`), whereas the uncapped **MTP-off** cell (`jr-rb0`, Qwopus) showed **0%** (`MEASURED`, `2026-07-13-1138-27b-quality-tuning.md`).
- **SUPERSEDED — `--reasoning-budget 2048` depth default ("How to apply it"):** `1024` is a shallow-prompt (`~50–100` token) result only, and the `2048` depth recommendation was `INFERRED`. In the forthcoming depth follow-up (64k/128k/132.9k): at **64k**, 27B TS% was **68 / 75 / 79** at `1024 / 2048 / 4096`; at **128k**, **68 / 73 / 73** (`MEASURED`, `reps=2`, [`2026-07-13-1657-27b-quality-at-depth-detailed.md`](../findings/quality/2026-07-13-1657-27b-quality-at-depth-detailed.md)); at **~132.9k**, raising 27B budget **4096 → 16384** moved TS% by **+0.3 pts** (`t=0.37`, `ns`) for **+60 s** per reply (`156.9 → 216.7 s`, `MEASURED`, [`2026-07-14-0000-hardest-tasks-27b-vs-35b.md`](../findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md)).
- **CORRECTED — "100% task accuracy" scope (intro, closing paragraph):** **100% on the 11 deterministic tasks** (`MEASURED`, `2026-07-13-1138-27b-quality-tuning.md`); the other 3 tasks are judge-scored (`0–5` rubric), and `un-nmax5` / `un-pmin075` scored `91%` deterministic at `n=1`.
- **NOTE — Capture & file provenance ("The tuning payoff", "How to apply it"):** `"40-55%"` is `INFERRED` across rows (`jr-rb1024` vs `jr-rb0` is `−42%` total tokens, `−56%` ttfa); `min_p 0` was not sent during this capture (server default `0.05` applied; `CLAIMED` in `capture.py:140`, `MEASURED` in `/props`); `/home/dev/models/gguf/Qwen3.6-27B-MTP-Q4_K_M.gguf` is no longer present at that path (HF: `unsloth/Qwen3.6-27B-MTP-GGUF`).

---
*Provenance: all performance/quality numbers are MEASURED on the R9700 (RDNA4,
gfx1201) with llama.cpp Vulkan b9950. The recommended sampling values are CLAIMED
from the Qwen3.6 model card. reps=1; open-ended tasks scored by a blind LLM judge.*
*(NOTE 2026-12-01: ratios such as `2.25x` and `40–55%`, the `~1.6 GiB` delta, and the `2048` depth default are `INFERRED` from measured rows; `min_p 0` was recommended on the model card but not sent in capture.)*
