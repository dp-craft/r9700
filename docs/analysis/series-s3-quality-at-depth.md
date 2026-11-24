# Series S3 — quality at depth: article skeletons
**Updated 2026-11-23** after the errata pass on the source reports (CANDIDATES §4 tags; markers dated 2026-11-23 in the reports).
**Date:** 2026-11-23. **Plan:** `2026-11-23-0830-article-series-analysis.md` §3.3 (tiers, errata and measurements are defined there). Every number below is copied from TOPIC-MAP, CANDIDATES or the named source report section (opened to confirm), with its tag and doc label; nothing is recomputed, and lines marked *spot check* were read in the source for this file.

## Series card
- **Reader:** readers of the four July posts; people choosing reasoning budget, sampler and model for local agentic coding.
- **Arc:** In July we said "cap the thinking budget, it is free" from 50–100-token prompts, and named depth as the open gap. S3.0 corrects the four published pieces; S3.1 closes the gap for the July models at ~132.9k tokens; S3.2 asks which served model to run and needs a new campaign first.
- **Reading order:** S3.0 (corrections) → S3.1 → S3.2. **Publishing order** (AN §5): S3.0 is desk work done before post #7; S3.1 is post #7; S3.2 comes after the first ten (after S2.4 in AN §5).
- **Link chain:** every corrected July post gets a dated note linking to S3.1; S3.1 links back to the corrected posts and to S1.1 (setup and method), and forward to S3.2; S3.2 links to S3.1 for history and forward to S6.3.
- **Every post repeats:** checkpoint by its doc name (July: Qwen3.6-27B, Qwen3.6-35B-A3B, Ornith-1.0-35B, Gemma-4-31B; never Qwen3.8-27B or Ornith 1.5 for July data) · llama.cpp Vulkan b9950 (`961e4b26a`), kernel 6.17, ROCm 7.x as recorded, not today's fixpoints · `-ub 2048 -b 4096 -fa on`, KV per cell, MTP on/off per cell, ctx and prompt depth · sampler and budget per cell · tasks × reps, and the resolution limit (≳12 pts at 5 tasks) · grader = `tsc + eslint + vitest` with the pre-grade self-check · the reference ladder (haiku/sonnet/opus) is one-shot at ~550–620 tokens, never depth-matched · peak VRAM/GTT as sampled, in MiB.

---

## S3.0 — Revision of the four published articles (work item, not a post)
**Tier:** B · **Sources:** published ×4; T04, T16, T22; CAND §4 "docs/articles"; AN §6.2 last row, §6.3 · **Slot:** desk work before post #7 (AN §5); best done before S1.1 links back to them · **Effort:** 2–3 h (`INFERRED`, AN §4.1)
**Proposed status** (AN §6.3; owner decision 3 in AN §7: fixing decided 2026-11-23, the form, notes vs archive, is still to confirm): dated correction notes in three, archive *reasoning-budget-and-how-we-know* as a duplicate. Reconcile with `notes/plans/2026-11-04-repo-restructure-status.md` (by file only; per digest 04 its per-article proposals agree with this column).

**Shared facts every note uses** (all `MEASURED`, 2026-07-13 27b-quality-tuning, Results table, *spot check*): the 7.1% runaway appears on the three uncapped **MTP-on** cells `un-nmax5`, `un-pmin075`, `un-pmin05`; the uncapped **MTP-off** cell `jr-rb0` shows **0%**. Think tokens: `jr-rb0` 1,736, `jr-rb2048` 1,262, `un-nmax5` 2,957, `un-pmin075` 3,690, `un-pmin05` 3,746. Peak VRAM column is "VRAM@peak MiB": `jr-rb0` 18711, `un-rb1024` 20321, `un-nmax5` 20652. The source doc's own legend was corrected in the errata pass 2026-11-23 and now reads "7.1% on every uncapped MTP-on B4 cell; 0% on all capped and on the uncapped MTP-off `jr-rb0`" (CORRECTED 2026-11-23); its Summary now says rb0 produced "the most thinking of the jackrong cells, 1736 tok".
**Depth pointer every note carries:** at 64k TS 68/75/79 at budget 1024/2048/4096, at 128k 68/73/73 (`MEASURED`, reps=2, 2026-07-13 27b-quality-at-depth-detailed, TL;DR); at ~132.9k the 27B's 4096 → 16384 moved TS +0.3 pts, t=0.37, for +60 s per reply (`MEASURED`, 2026-07-14 hardest-tasks-27b-vs-35b, Axis 2). Link: S3.1.

### `docs/articles/2026-07-16-27b-coding-model-on-one-amd-card.md` → correction note (keep)
| where | printed | corrected statement | tag · doc |
|---|---|---|---|
| L1, L7–8, L22, L24–27, L34 | "2.25x for free", "two GGUF builds of the same model", "MTP is a pure win" | The 2.25x (70.3 vs 31.1 tok/s, reps=1) compares two different files: unsloth `Qwen3.6-27B-MTP-Q4_K_M` vs jackrong `Qwopus3.6-27B-v1-preview-Q4_K_M`. MTP on vs off on the same file: 2.0x at 32K, 27.8 → 55.2 tok/s. Heading → "no task-accuracy cost". MTP is not guaranteed output-preserving: on the 35B MoE at ctx 4096, at a fixed seed, MTP off and on emit different text (`MEASURED`, n=1, mtp-sampler-tax); this was not measured on this 27B | `MEASURED` · 2026-07-13 27b-quality-tuning (Models line); 2026-07-13 27b-serving-substrate; 2026-07-16 mtp-sampler-tax |
| L36–39 | "no quality tax for the speed" | add the limits: MTP costs wall time at 200K for a short answer (3 depths), and lowers per-stream decode 8–15% at 4 streams (−8% on Vulkan / f16: 47.5 → 43.5 tok/s); both on a 35B, not this 27B | `MEASURED` · 2026-07-11 deep-context-35b; 2026-07-11 campaign-combo35b |
| L13, L18–19 | "ROCm 7.x … kernel 6.17", "stock ROCm 7.x install" | keep as the stack of record; add "measured on b9950 / kernel 6.17; today's box runs ROCm 10.1, kernel 7.0.0-38, llama.cpp b11448; not re-measured there" | fixpoints · CLAUDE.md |
| L43, L75 | "18.7 GiB … 20.7 GiB", "~20.3 GiB VRAM" | 18707–18718 MiB with MTP off (`jr-rb0` 18711, peak `jr-rb2048` 18718) and 20321–20652 MiB with MTP on (`un-rb1024` 20321, peak `un-nmax5` 20652): 18.3 and 20.2 GiB. The column is MiB; the source report's own "18.7/20.7 GiB" was corrected 2026-11-23 | `MEASURED` · 2026-07-13 27b-quality-tuning |
| L56–58 | "Uncapped runs … 7.1% runaway rate" | "three uncapped MTP-on cells: 7.1%; the uncapped MTP-off cell: 0%" | `MEASURED` · same |
| L88–89 | "consistent across all three uncapped cells" | "consistent across the three uncapped MTP-on cells; the uncapped MTP-off cell showed 0%" (added in the skeleton review 2026-11-23) | `MEASURED` · same |
| L76–79 | "use `--reasoning-budget 2048` as the default" for 10–50K | replace with the depth pointer; 1024 is a shallow-prompt result only | `MEASURED` · detailed; hardest-tasks |
| L1 (teaser), L6, L103 | "100% task accuracy" | "100% on the 11 deterministic tasks" (the 3 open-ended tasks are judge-scored). Not in AN §6.3; from the article's own L87–88 | `MEASURED` · 2026-07-13 27b-quality-tuning legend |
| teaser L5–12, L14, L18 | "two GGUF builds", "2.25x … zero accuracy cost", "7.1% to 0%", "2048 for real workloads" | same corrections, one line each; the teaser's "under 21 GiB" is true in MiB and can stay | as above |

### `docs/articles/2026-07-16-assumptions-vs-reality.md` → correction note (keep; its flag story, assumption 3, stands and is cited by C4)
| where | printed | corrected statement | tag · doc |
|---|---|---|---|
| L21 | "uncapped produced the most thinking of any config we ran" | "the most thinking of the jackrong (MTP-off) cells"; three uncapped MTP-on cells thought more (2,957 / 3,690 / 3,746) | `MEASURED` · 2026-07-13 27b-quality-tuning |
| L24–25 | "more than the entire 2048-token cap" | delete: 1,736 is below 2048; keep "more than its own rb2048 config (1,262)". Wrong in the long form too, not only the teaser (AN §6.3 *spot check*) | `MEASURED` · same |
| L33–40, L47–48, L70–71 | "Every uncapped config ran away at the same rate", "whether the budget is capped at all" | "every uncapped MTP-on config ran away at 7.1%; the uncapped MTP-off config did not". The draft-knob refutation stands (knobs are live, gate draft depth, not reasoning length). With one runaway task per cell at n=1, the data cannot separate "uncapped" from "uncapped with MTP on" | `MEASURED` · same; last sentence `INFERRED` |
| L94–96 | "2048 as the depth-safe default" | depth pointer | `MEASURED` · detailed; hardest-tasks |
| L106 | "(consistent across all three uncapped cells)" | "consistent across the three uncapped MTP-on cells; the uncapped MTP-off cell showed 0%" (added in the skeleton review 2026-11-23) | `MEASURED` · same |
| L108–111 | "depth … untested" | "tested since: see S3.1" | — |
| teaser L5, L7 | "1,736 … more than our 2048 cap"; "Every uncapped config ran away at exactly 7.1%" | as L24–25 and L33 above | `MEASURED` · 2026-07-13 27b-quality-tuning |

### `docs/articles/2026-07-16-reasoning-budget-and-how-we-know.md` → archive (duplicate of *assumptions-vs-reality*)
Archive banner: "Superseded 2026-11-xx: same sweep and correction story as *assumptions-vs-reality*; the depth follow-up is S3.1." If the owner keeps it instead, the edits are:
| where | printed | corrected statement | tag · doc |
|---|---|---|---|
| L51–53 (teaser L6) | "Every uncapped config … showed the same pathology" | contradicted by its own table row L30 (`jr-rb0`, uncapped, 0%); use the shared wording | `MEASURED` · 2026-07-13 27b-quality-tuning |
| L90–94 (teaser L14) | 2048 for agentic depth | depth pointer | `MEASURED` · detailed; hardest-tasks |
| L60–61 (teaser L8) | "The one variable that actually correlates with every runaway, cleanly, is the missing budget cap"; "The real cause, confirmed by a follow-up run, was simply the missing budget cap" | the follow-up refuted the draft knobs; it did not confirm the cap (the uncapped MTP-off cell showed 0%). Use the shared wording (added in the skeleton review 2026-11-23) | `MEASURED` · same; the reading `INFERRED` |
| L98–101 | next step "8K/16K/32K context, reps=3" | not what ran: the follow-ups are 64k/128k at reps=2 (2026-07-13 27b-quality-at-depth-detailed) and ~132.9k at 5 tasks × 3 reps (2026-07-14 hardest-tasks-27b-vs-35b) | doc labels |

### `docs/articles/2026-07-16-reasoning-budget-free-lunch.md` → correction note (keep)
| where | printed | corrected statement | tag · doc |
|---|---|---|---|
| L1, L3–7 | free lunch in "every reasoning model's default" | holds for shallow prompts; at 64k the 1024 cap is 11 pts below 4096 (68 vs 79) | `MEASURED`, reps=2 · detailed, via TOPIC-MAP T16 |
| L9, L16–17 | "Any Qwen3.6-class or DeepSeek-style model should show the same shape" | tag it `INFERRED`; add: on Qwen3.6-35B-A3B at ~132.9k the larger budget wins, rb4096 73.3 vs rb16384 77.5, Δ −4.3, t=−5.45 | `MEASURED` · hardest-tasks, Combinations |
| L47–50 | "every uncapped config carries a 7.1% runaway rate" | contradicted by its own table L36 (`jr-rb0`, 0%); use the shared wording | `MEASURED` · 2026-07-13 27b-quality-tuning |
| L5–6 (teaser L1) | "dropped from 7.1% to 0%" | "from 7.1% on the uncapped MTP-on cells to 0% capped" (added in the skeleton review 2026-11-23) | `MEASURED` · same |
| L85 | "the uncapped runaway rate is consistent across all three uncapped cells we ran" | "consistent across the three uncapped MTP-on cells; the uncapped MTP-off cell showed 0%", as the article's own table L36–38 shows (added in the skeleton review 2026-11-23) | `MEASURED` · same |
| L74–77, L87–90 | 2048 depth-safe; depth "untested … the next phase" | depth pointer; link S3.1 | `MEASURED` · detailed; hardest-tasks |
| teaser L9, L11 | "Every uncapped run … 7.1%"; rb0 "the most thinking of any config we tested (1736 tokens)" | shared wording; uncapped MTP-on configs reached 2,957 and 3,690 (CAND §4); the source table adds 3,746 | `MEASURED` · same |


**Candidates for the free-lunch note, from the article-pipeline fact-check stress test (2026-11-24; added on the owner's
word).** Not yet verified by a second reader: the S3.0 session checks each against the cited source before it enters a
note. None needs a re-run; all trace to committed files. `A:`/`P:` = article/teaser line; QT =
`docs/findings/quality/2026-07-13-1138-27b-quality-tuning.md`, RV =
`docs/research/models-sampling/2026-07-15-1000-qwen36-sampling-thinking-budget-variance.md`, campaign =
`campaigns/quality/2026-07-13-1138-27b-quality-tuning/`.

| where | printed | candidate correction | source |
|---|---|---|---|
| A:19–20, A:40, P:3 | "two GGUF builds — one with MTP on, one off"; `jr-*` = "jackrong build" | `jr-*` is Jackrong's `Qwopus3.6-27B-v1-preview` fine-tune, a different checkpoint: every `jr-*` number (the rb0 1,736 vs 1,262 think tokens, the 0% uncapped MTP-off cell, decode 30.9) is Qwopus, and the MTP on/off contrast is confounded with the weights (the 27b-card article has the same row above) | campaign `configs.jsonl`; QT:14 |
| A:22–23, A:69, A:100 | sampling "min_p 0" | min_p was never sent (only temp, top_p, top_k), so the server default applied (0.05 per a `bench/quality/capture.py:140` comment, `CLAIMED`, not checked against llama.cpp) | campaign `run_capture.sh:93–95`; QT:24, QT:88 |
| A:52–58, P:11 | "on this build, `0` … means *uncapped*" | open, not settled: the b9950 `--help` documents 0 as "immediate end"; one cell, n=1, on Qwopus; QT marks it OPEN | QT:65; RV:90–92 |
| A:4, P:1 | "cut tokens and latency 40–55%" | `INFERRED` recompute: Qwopus 1024 vs uncapped −42% total tokens, −56% time to answer; the unsloth comparisons (−54…−62%, −59…−73%) are confounded by draft parameters; no comparison gives 40–55% | QT:36–45 |
| A:43–45, P:8 | judge score "dips from 1024 through 2048 and uncapped" | rises 512 → 1024, then stays within ~0.3 points (reps=1, 3 judged tasks); Qwopus uncapped 4.61 is above its 1024 (4.56) and 2048 (4.28) caps | QT:36–45 |
| A:31–41 (table) | omits `un-pmin05` | add it (uncapped, det 100, judge 3.17, runaway 7.1%, think 3,746); give each uncapped MTP-on label its draft setting; add n=1 | QT:28, QT:45 |
| A:20, P:3 | "14 hard agentic-coding tasks" | "14 hard reasoning and coding tasks (11 auto-graded, 3 judge-scored)" | campaign `inputs/tasks/tasks.jsonl`; QT:92 |
| A:99–101 (footer) | "all performance/quality numbers are MEASURED" | tag the 40–55%, the "any model shows the same shape" claim and the 2048 depth default `INFERRED` inline | rows above |
| P:19 | `#ROCm` | the runs used llama.cpp Vulkan/RADV b9950: drop the tag or use `#Vulkan` | QT:13 |
| A:60–61 (hero chart caption) | no n, build or checkpoint | add "reps=1, b9950, Qwopus and unsloth"; footnote that ∞ = `--reasoning-budget 0` on Qwopus (the open reading above) | campaign `results/charts/reasoning_budget_sweep.svg` |
| A:66 | local model path `/home/dev/models/gguf/Qwen3.6-27B-MTP-Q4_K_M.gguf` | name the HF repo and file; the local file is gone | — |

**Done when:** four long forms and four teasers carry a dated note or archive banner; the source legend of 2026-07-13 27b-quality-tuning is fixed (done in the errata pass 2026-11-23, see Shared facts); `docs/reindex.py` still passes. If a teaser is already live on LinkedIn, the correction goes there as an edit or comment, too (`INFERRED`; owner's call).

---

## S3.1 — The free lunch at 128k: what survives at depth
**Tier:** A (the recommendation, hardest-tasks, detailed and pre-summary errata are handled; the acceptance conflict stays open and is not needed for the piece; the recommendation doc's meta `campaign:` line and the hardest-tasks 35B budget were settled by the owner 2026-11-23) · **Sources:** C9/T16, T15 · **Publishing slot:** #7 (AN §5), carries S3.0 · **Size:** long form ~115 lines, teaser ~1,500 chars
**Hook:** "In July we told you to cap a reasoning model's thinking at 1,024 tokens. At ~133k tokens of real TypeScript context, quadrupling the 27B's budget moved quality by 0.3 points and cost a minute per reply."
**Thesis:** At ~132.9k the dense 27B gains nothing from a bigger budget while the 35B MoE does; the vendor's coding sampler beats every alternative; quant choice is an honest null; the wall is lint and types; best-of-3 with the toolchain as judge beats every knob.

**Outline** (departs from C9: opens with the July corrections, splits budget into dense vs MoE, cites hardest-tasks instead of the recommendation doc, and moves the GTT spill into the limits)
1. **What July said, and what was wrong in it.** The shallow result, the S3.0 corrections (7.1% on three uncapped MTP-on cells; `jr-rb0` 0%), and the stated gap. Evidence: 2026-07-13 27b-quality-tuning (`MEASURED`, reps=1).
2. **The test.** 5 hardest TS-TDD tasks, every reply at ~132.9k tokens, 14 cells × 5 × 3 = 210 replies, `tsc + eslint + vitest` with self-check; 0 grade errors. Resolves only ≳12 pts (`INFERRED` in the doc). Evidence: hardest-tasks header, Uncertainty.
3. **Budget on the dense 27B.** 64k: 68/75/79 at 1024/2048/4096; 128k: 68/73/73 (`MEASURED`, reps=2, detailed). ~132.9k: 4096 → 16384 +0.3 pts, sd 1.8, t=0.37, 156.9 → 216.7 s per reply (`MEASURED`, hardest-tasks Axis 2). At 4096 the 27B Q4_K_M hit the cap on every reply (4095 × 15); the rb4096 cell means are 3433–4095, and some replies stopped well short of the cap (Q5_K_M f16 `async-memo` 1501 / 4073 / 538) (`MEASURED`, hardest-tasks Results and Axis 2, Prediction 3). Do not quote "saturated in every cell, 3629–4095" from the 2026-07-15 research doc: it is a five-cell snapshot taken before the campaign finished.
4. **The MoE is different.** 35B rb4096 73.3 vs rb16384 77.5, −4.3, t=−5.45 (`MEASURED`, hardest-tasks Combinations; the doc calls it marginal under Bonferroni). Unlimited: 14 of 15 replies identical to 16384; the one it freed ran to 31,093 think tokens and fell 77 → 45 (`MEASURED`, Axis 2).
5. **Use the vendor's coding recipe whole.** temp 0.6 77.5; general preset 62.1, −15.4, t=−3.41; temp 0.3 −7.5, t=−2.60, ns (withdrawn); pp alone −6.3, ns (`MEASURED`, Axis 3; 35B only, at budget 16384). Recipe `CLAIMED`, Qwen3.6-35B-A3B card.
6. **Quant is an honest null.** Q4_K_M 78.3, Q4_K_XL 69.8, Q5_K_M 76.5, Q6_K 80.9; largest |t| 1.98 vs 2.776 (`MEASURED`, Summary §1).
7. **The wall, and the lever that works.** lint 0.36, types 0.47 vs tests 0.84, edge 0.87, reuse 0.99; nothing moves it. Best-of-3 +4.6 to +17.5 pts; hard@R 20% vs hard@1 7% (`MEASURED`, strict-code wall; Fluctuation).
8. **A config and its limits.** 35B full answer 60.9 s vs 27B Q4_K_M 156.9 s, Q6_K 212.6 s, all at budget 4096 (`MEASURED`, Results); hardest-tasks' Recommended config now sets the 35B at 16384 (CORRECTED 2026-11-23, owner decision), where its full answer takes 96.2 s (~1.6x / ~2.2x, `INFERRED`), so name the budget beside every speed ratio; worst-of-3 11 at budget 4096 and 19 at 16384, vs the 27B Q4_K_M's 57 (`MEASURED`, Fluctuation table); GTT spill 1551–2841 MiB in all 14 cells, OPEN, so no unattended-use advice (`MEASURED`, Health).

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| 27B budget 4096 → 16384 at ~132.9k | +0.3 pts, t=0.37; +60 s (156.9 → 216.7 s) | `MEASURED` | 2026-07-14 hardest-tasks-27b-vs-35b, Axis 2 | quotable |
| 27B budget curve at 64k / 128k | 68/75/79 · 68/73/73 (1024/2048/4096) | `MEASURED`, reps=2 | 2026-07-13 27b-quality-at-depth-detailed, TL;DR, §3.1 | quotable (its §8 was corrected 2026-11-23 to match §9; neither touches these rows) |
| 35B budget rb4096 vs rb16384 | 73.3 vs 77.5, Δ −4.3, t=−5.45, SIGNIFICANT | `MEASURED` | hardest-tasks, Combinations (model × budget row) | quotable: Axis 2 now carries a CORRECTED 2026-11-23 note (its 35B deltas are cross-model; the within-model test is this row), and the recommendation doc now reads it as "4096 → 16384 = +4.3 … the MoE benefits" (CORRECTED 2026-11-23); hardest-tasks' Recommended config now sets the 35B at 16384 (CORRECTED 2026-11-23, owner decision) |
| general preset vs coding recipe (35B) | 62.1 vs 77.5, −15.4, t=−3.41 | `MEASURED` | hardest-tasks, Axis 3 | quotable |
| quant ladder | 78.3 / 69.8 / 76.5 / 80.9, max \|t\| 1.98 | `MEASURED` | hardest-tasks, Summary §1 | quotable as a null only |
| wall and rerun | lint 0.36, types 0.47 vs tests 0.84; rerun +4.6 to +17.5 | `MEASURED` | hardest-tasks, strict-code wall; Fluctuation | quotable |
| 35B vs 27B speed | full answer 60.9 vs 156.9 s (2.6x; 3.5x vs Q6_K's 212.6 s), at budget 4096; decode 115.7–120.2 vs 32.6–46.1 tok/s | `MEASURED` times and rates, `INFERRED` ratios | hardest-tasks, Results, Recommended config | quotable with the budget named: the takeaway reads "~2.6-3.5x faster to a full answer at budget 4096 (decode 2.6-3.7x)"; the Recommended config (CORRECTED 2026-11-23, owner decision) sets 16384 and gives ~1.6x / ~2.2x there (96.2 s, `INFERRED`); the recommendation doc now reads "decodes 2.6–3.7× faster (1.6–2.2× to a full answer)" (CORRECTED 2026-11-23) |

**Visuals** (fit judged by name, except `objective_breakdown` and `rerun_value`, whose captions I read in hardest-tasks)
- Existing: `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/charts/objective_breakdown.svg` (hero candidate: the wall), `…/rerun_value.svg`, `…/fluctuation.svg`, `…/detailed/d2_quant_quality.svg`, `…/quality_vs_time.svg`; `campaigns/quality/2026-07-13-1657-27b-quality-at-depth/results/charts/detailed/d2_budget_depth_quality.svg`, `…/detailed/d3_budget_depth_cost.svg`; July recap: `campaigns/quality/2026-07-13-1138-27b-quality-tuning/results/charts/reasoning_budget_sweep.svg` (PNG already in `docs/articles/assets/`).
- To make: budget at ~132.9k (27B 4096/16384; 35B 4096/16384/unlimited) as connected lines: `bench/quality/make_charts.py --campaign <hardest-tasks dir>` with a `sweeps.json` (owning tool per CLAUDE.md). PNG exports of every chart used.

**Do not claim**
- Anything about Qwen3.8-27B, Ornith 1.5 or Qwen3.5-35B-A3B: all data is Qwen3.6-27B and Qwen3.6-35B-A3B on b9950, kernel 6.17.
- A ranking: 5 tasks resolve only ≳12 pts; no quant is "best".
- Sampler findings for the dense 27B (every sampling cell is the 35B, at 16384 only), or that pp causes the quality loss.
- That the MoE budget effect is robust: one of 13 comparisons, marginal under Bonferroni (doc's own words).
- "Local is close to haiku": the reference ladder is one-shot at ~550–620 tokens.
- That any config is safe unattended (GTT spill OPEN); that q8_0 KV is fine at 128k (detailed §8 now reads "Prefer q8 at 128k for headroom, but only after validating stateful/parser tasks", CORRECTED 2026-11-23; q8 tanks `lru-cache`); that the budget optimum "falls with depth" (the superseded doc now carries SUPERSEDED notes, 2026-11-23: clean re-grade 128k 68→73→73%); that the 7 → 20% hard-pass gain is a 35B property (the pre-summary now says it is not 35B-specific: Q6_K and four 35B cells, CORRECTED 2026-11-23).
- That Qwen's 32,768 was tested: it does not fit behind a ~132.9k prompt in a 163840 window (`INFERRED`, 2026-07-15 research doc).
- MTP draft acceptance under presence_penalty 1.5: the hardest-tasks report carries an OPEN CONFLICT (81.5 → 77.4% in this campaign's rows vs 83 → 66% in the n=2 depth probe).

**Before writing**
- [ ] S3.0 done (AN §6.3): the notes on the four published articles.
- [x] The 27b-quality-tuning legend (done in the errata pass 2026-11-23: "7.1% on every uncapped MTP-on B4 cell; 0% on all capped and on the uncapped MTP-off `jr-rb0`").
- [x] Recommendation doc: the 2.6–3.7x ratio, the best-of-3 at rb16384 sentence, the −4.3 reading (done in the errata pass 2026-11-23: "decodes 2.6–3.7× faster (1.6–2.2× to a full answer)"; best-of-3 "costs ~1.4× the wall-time of one Q6_K reply" at 16384; "4096 → 16384 = +4.3 … the MoE benefits"). The meta `campaign:` line now names the hardest-tasks campaign (CORRECTED 2026-11-23, owner decision); the article still cites hardest-tasks directly (AN §4.2 S3.1; CAND §4 quality). The recommendation doc's Config 3 Δ and floor were restated for budget 16384 after the skeleton review (−0.8, ns; worst-of-3 19).
- [x] hardest-tasks: speed wording, Axis 2 cross-model deltas, "~3 orders of magnitude" KLD remark, Recommended config's 35B budget (done in the errata pass 2026-11-23: takeaway "~2.6-3.5x faster to a full answer at budget 4096 (decode 2.6-3.7x)"; Axis 2 note names rb4096 vs rb16384 −4.3, t=−5.45 as the within-model test; KLD remark now "~1 order of magnitude", `INFERRED`; Recommended config now sets the 35B at 16384, CORRECTED 2026-11-23 on the owner's decision).
- [x] Detailed doc §8 vs §9 on q8_0 at 128k; pre-summary rerun-gain attribution (done in the errata pass 2026-11-23: §8 now conditions q8 at 128k on validating stateful/parser tasks; the pre-summary now gives hard 7% → 20% on Q6_K and four 35B cells).
- [ ] Name the budget beside every 35B speed ratio: 2.6x / 3.5x to a full answer at budget 4096 (hardest-tasks takeaway), ~1.6x / ~2.2x at 16384 (Recommended config, CORRECTED 2026-11-23); all four ratios `INFERRED`. Best-of-3 at 16384 is 288.6 s, more than one Q6_K reply (212.6 s). The acceptance conflict (81.5 → 77.4 vs 83 → 66) stays open and is not needed for this piece: do not quote it.
- [ ] Say "the 1024 cap is shallow-only" in the article body (AN §3.3).

**Teaser angle:** "We said cap it. At depth, the budget is a no-op on the dense model; the sampler and a second try are what matter."
**Forward link:** S3.2 — the same suite on the models we serve today.

---

## S3.2 — Which local coder? The served models on strict TypeScript
**Tier:** C (L) · **Sources:** new; T15, T16 · **Publishing slot:** after the first ten (AN §5: after S2.4) · **Size:** long form ~110 lines, teaser ~1,500 chars
**Hook (would read):** "We scored the three models we actually serve on five hard TypeScript tasks at ~120k tokens, three reps each, graded by `tsc`, `eslint` and `vitest`. [Result line: resolvable gap or level within noise.]"
**Thesis:** A model comparison needs the models that are actually served, the same suite and ≥3 reps; the July comparison is its history section.
**Kills the article:** the Radiance and Sly arms cannot be served through the harness, so only GGUF stand-ins on llama.cpp get scored (that is not the served stack); or any arm shows interrupted or spill-degraded rows that cannot be re-collected. If all deltas stay under ~12 pts, the piece shrinks to "level within noise" plus the routing table and may fold into S6.3.

**Outline**
1. **Why July does not answer it.** Qwen3.6-35B-A3B 73.3% vs Ornith-1.0-35B 62.2%, t=−1.16, not significant (`MEASURED`, 2026-07-19 ornith-vs-gemma); three of the four current models have no TS-TDD score (TOPIC-MAP T15).
2. **The suite and its power.** The 5 hardest-tasks tasks at ~120k, 3 reps, grader self-check; resolves ≳12 pts (`INFERRED`, hardest-tasks Uncertainty); the doc advises more tasks, not reps (one extra task is designed in `2026-07-15-pricing-deferred-task-design.md`, by file only).
3. **The arms.** Qwen3.8-27B on llama.cpp b11448, Ornith 1.5 on Radiance, Qwen3.5-35B-A3B on Sly `triton_unfused`; temp per model card (`CLAIMED`). Each model runs on its own engine, so this compares served stacks, not bare models: say so. To be measured.
4. **Scores.** TS%, 95% CI, rep sd, hard@1 / hard@R, objective vector per arm. To be measured.
5. **Budget axis.** 4096 vs 16384 per arm (T16 idea, folded in); tests whether the dense/MoE split of S3.1 holds on the new checkpoints. To be measured.
6. **Speed and memory per cell.** Full-answer s, decode, peak VRAM/GTT from `vram_sampler.py`. To be measured.
7. **History.** The July round: Ornith-1.0-35B steadier (within-task sd 7.4 vs 12.9), weaker on types (0.33 vs 0.58) and edge (0.63 vs 0.87); Gemma-4-31B 56.6% at n=1 on ROCm (`MEASURED`, ornith-vs-gemma).
8. **What it licenses.** A routing table by task type and failure floor, not a leaderboard, unless a gap clears ~12 pts.

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| July: Qwen3.6-35B-A3B vs Ornith-1.0-35B | 73.3 vs 62.2 TS%, Δ −11.0, t=−1.16 | `MEASURED` | 2026-07-19 ornith-vs-gemma, TL;DR / Per-task | quotable as history |
| July: within-task sd | 7.4 vs 12.9 ("~1.7× less noisy", ratio `INFERRED`) | `MEASURED` | same, TL;DR / Fluctuation | quotable (CORRECTED 2026-11-23: was "half as noisy") |
| July: decode | 70.9 vs 120.1 tok/s (35B with MTP); "~1.7× decode deficit", ~1.8× full-reply (111.5 vs 60.9 s), ratios `INFERRED` | `MEASURED` | same, Results; Speed & memory | quotable (CORRECTED 2026-11-23: was "~2×") |
| July: Gemma-4-31B | 56.6% TS, n=1, CI [33,80] | `MEASURED` | same, meta | do not quote as a ranking (n=1) |
| Qwen3.8-27B TS% | — | — | — | to measure: production-trio run (AN §4.3 row S3.2) |
| Ornith 1.5 TS% | — | — | — | to measure: same run |
| Qwen3.5-35B-A3B TS% | — | — | — | to measure: same run |

**Visuals**
- Existing (history, fit by name): `campaigns/quality/2026-07-19-0000-ornith-vs-gemma/results/charts/fluctuation.svg`, `…/objective_breakdown.svg`, `…/scorecard.svg`.
- To make: none until the run; `run_capture.sh` then emits charts via `bench/quality/make_charts.py` and `make_charts_detailed.py`. PNG exports.

**Do not claim**
- Any score for Qwen3.8-27B, Ornith 1.5 or Qwen3.5-35B-A3B before the run; July scores stand for their own checkpoints only.
- That July was a same-day matched pair: ornith-vs-gemma now states that its 35B row is reused from hardest-tasks `a3b-d128-f16-rb4096` (73.3, 60.9 s, 27,081 / 1,551 MiB), "a cross-campaign comparison run 5 days earlier, not a same-session run" (CORRECTED 2026-11-23), and its judge score comes from the prior campaign (doc Caveats). The prompts there are ~85–133k vs ~132.9k (`INFERRED`).
- Engine-free model rankings (each arm is model + engine); speed parity Ornith vs 35B "without MTP" beyond the doc's `INFERRED` wording.
- Anything from Gemma at n=1.

**Before writing**
- [ ] Serving hook: `bench/quality/run_capture.sh` serves only through `serve_llamacpp.sh` (L44, L213, *spot check*), so the Radiance and Sly arms need an engine/base-URL mode. Recommended tool change (iron rule 6): extend `run_capture.sh`, not a one-off driver (AN §4.3, §4.4).
- [ ] Scaffold via `/benchmark-new-campaign` as the stated TS exception; `gpu_exclusive.sh` before each boot; memory column via `/benchmark-results` (AN §4.3).
- [ ] Owner decision 2 (AN §7): the `triton_unfused` correctness check; this run's Qwen3.5 arm partly answers it.
- [x] Ornith-vs-gemma errata (sd ratio, speed ratio) fixed before quoting history (done in the errata pass 2026-11-23: "~1.7× less noisy (within-task sd 7.4 vs 12.9)", "~1.7× decode deficit (70.9 vs 120.1 t/s)", ~1.8× full-reply; the 35B row is marked as reused from 2026-07-14).
- [ ] Optional: 2 more Gemma reps on ROCm (AN §4.3).

**Teaser angle:** "The July model comparison used models we no longer serve; this is the rerun on the ones we do."
**Forward link:** S6.3 — the stack we would run today.
