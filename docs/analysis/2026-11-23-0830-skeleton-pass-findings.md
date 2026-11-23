# Skeleton pass — new errata, plan corrections and tool gaps

**Date:** 2026-11-23. **Sources:** the seven workers that wrote `series-s1…s7-*.md` each opened the source report sections
their articles quote. This file collects what they found that is in neither `docs/articles/CANDIDATES.md` §4 nor
`docs/articles/TOPIC-MAP.md`. **Relation to the other files:** `2026-11-23-0830-article-series-analysis.md` is the plan;
the series files are the skeletons; this file is the fix list that came out of writing them.

Every figure below is a statement quoted from the doc named beside it; this file endorses none of them. Column
**checked**: `yes` = re-checked in the file for this write-up (line given); `reported` = the worker's reading, not re-checked.
No tier changed as a result of the skeleton pass. Several hooks and titles did (§1).

**Status after the errata pass (2026-11-23, owner-approved).** The tables below are kept as written; this is what
happened to each item:

- **§2, handled in the source doc:** rows 1, 2 (the tuning report; the published articles still repeat the claim), 4 (fixed on the owner's decision: the block now sets the 35B at 16384 and restates the speed ratios for that budget), 5 (the report and `CLAUDE.md` now say 24.8 GiB (25,400 MiB)), 6 (confirmed: the 35B row is the hardest-tasks row, noted), 9 (noted: 100.2 vs 86.9 is within request-to-request spread at n=2–3; a rerun settles it), 10 (both guides now give both dates: decided 2026-10-24, first committed 2026-10-25), 11, 12, 13, 17 (noted).
- **§2, not handled:** row 3 (published article, part of S3.0), row 7 (stew675 build comparison, behind a tier-C article), rows 8, 14, 15 (hook wording in `CANDIDATES.md`), row 16 (a tag in `TOPIC-MAP.md`), row 18 (a writing rule, no doc fix).
- **§3:** all four handled. Row 2 was resolved the other way round: the review showed the "1.4× at 6.4 k" verdict is right, because it and "2.0× at 70 k" are both against hipfire with DFlash off; the table's 1.7× is against DFlash on, and its 70 k rows are DFlash off under a "DFlash on" column header. The doc now says so.
- **§4 and §5:** unchanged, nothing there was edited.

---

## 1. Corrections already applied to the plan

| where in the plan | was | now | evidence |
|---|---|---|---|
| §4.3 row S4.3 | Sly 1.9.1, Radiance 1.17.0 | Sly 1.11.0-rocm10.1 (arms `d`, `d0`), Radiance 1.17.0 with arm `a` on 1.11.0 | `campaigns/perf/2026-11-13-1143-27b-arms-speed/spec.json` L91–93, L137, L219 |
| §3.4 arc | hipfire "decoded 81% faster at short context" | adds: 512-token cap, and llama.cpp + MTP ahead on decode at 18k–73k | 2026-09-10 hipfire-final-analysis §3.3 (reported) |
| §3.4 S4.2 title, §3.7 S7.2 title | "between 8k and 160k"; "on every engine" | "with context depth"; "on both serving engines" | no flip measured beyond 98k; MXFP4 ran on Radiance and Sly only (reported) |
| §4.3 row S3.2 | serving-hook gap `INFERRED` | confirmed | `bench/quality/run_capture.sh` L44, L213 (checked) |
| §6.4 | `report.py` chart for cold vs warm "not checked" | it has none | `bench/core/report.py`: only the cold depth curve (checked by grep) |
| §6.5 | MRCR sample open | settled: 35 rows, `row` 0–102 step 3 | `campaigns/quality/2026-09-02-1437-mrcr-v2-qwen38-27b-q6k/results/results_128k_medium.csv` (checked) |

Still open in the plan: TOPIC-MAP T07 and its Track C item 1 also say "Sly 1.9.1" for the arms-speed campaign. Either
the map or the spec is stale; the owner decides which.

---

## 2. New errata (not in CANDIDATES §4)

| # | doc | finding | affects | checked |
|---|---|---|---|---|
| 1 | `findings/quality/2026-07-13-1138-27b-quality-tuning.md` | Legend L30 says runaway is 7.1% "on every uncapped cell … the cause is the missing cap, not MTP/draft". The three 7.1% rows (`un-nmax5`, `un-pmin075`, `un-pmin05`) are all MTP on; the one uncapped MTP-off row `jr-rb0` (L38) shows 0. At 1 of 14 tasks, n=1, the table cannot separate "uncapped" from "uncapped with MTP on". | S3.0, S3.1, S1.2; three published articles repeat the claim | yes |
| 2 | same doc | The "rb0 produced the most thinking (1,736)" claim is contradicted by three rows, not two: 2,957, 3,690 and 3,746 (`un-pmin05`, L45). The long form of *assumptions-vs-reality* makes the claim too, not only the teasers. | S3.0 | yes (table) |
| 3 | `docs/articles/2026-07-16-27b-coding-model-on-one-amd-card.md` and its teaser | "100% task accuracy" covers the 11 deterministic tasks only. | S3.0 | reported |
| 4 | `findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md` §Recommended config | Still sets the 35B at budget 4096, while the doc's own 2026-07-16 re-analysis finds the 35B better at 16384 (rb4096 vs rb16384 −4.3, t=−5.45). Its "2.6x faster to a full answer" uses the rb4096 time. | S3.1, S6.3 | reported |
| 5 | `findings/quality/2026-07-19-0000-ornith-vs-gemma.md` meta L5, and `CLAUDE.md` "New-model benchmarking" | Ornith "25.4 GiB" is the table's 25,400 MiB peak (L23). Same slip as the published 27B article's 18.7 / 20.7 GiB. | S3.1, S3.2, S1.4 | yes |
| 6 | same doc | Its 35B row carries the same values as hardest-tasks `a3b-d128-f16-rb4096` (73.3, 60.9 s, 27,081 / 1,551 MiB): probably a reused row, not a same-session run (`INFERRED`). "Matched settings" needs a caveat. | S3.2 history section | reported |
| 7 | `findings/llamacpp/build-checks/2026-09-15-1029-stew675-buildcmp.md` | The two stock arms are different commits: Vulkan b10969 (391fac1), ROCm b10909 (a2878d3); the patch sits on fork point 790cf51aa (L12, L124–129). C14's hook (+20.1% ROCm, −11.9% Vulkan) is therefore not a clean patch effect. Header L11 says "ROCm 7.8.0", which looks like a tool version. | S2.4 (C14 hook) | yes |
| 8 | `docs/articles/CANDIDATES.md` C14 thesis | July Vulkan decode lead given as 42–46%; the 1833 sweep has +53% (115.0 vs 75.2). Different docs and shapes, but the range omits one. | S2.4 | reported |
| 9 | `findings/radiance/…0900…`, `…2232…`, `…1746…` (27B Sly DFlash2 decode at 10k: 122.3 / 100.2 / 86.9) | The three differ in more than ctx: slower of 2 reps at δ 0.5; mean of 2 at δ 0; mean of 3, δ not stated in the section read. A reconciliation run must hold δ and the statistic fixed. | S5.1, S5.3, S5.4, S4.2 | reported |
| 10 | `guides/vllm/settings.md` L113 vs `guides/vllm/historical.md` L22 | Date the Sly recipe dropped `HIP_FORCE_DEV_KERNARG=0`: 2026-10-24 vs 2026-10-25. | S5.2 | yes |
| 11 | `findings/vllm/2026-10-23-0023-…` meta and summary | Still says "now the default in every vLLM profile"; the later history (dropped, set again 2026-11-17) is not cross-noted. | S5.2 | reported |
| 12 | `research/vllm/2026-11-04-1702-…` meta | Tags the 6.6x ratio `MEASURED`; it is a ratio of measured rows (`INFERRED` under iron rule 1). | S5.4 | reported |
| 13 | `findings/radiance/2026-11-04-1746-…` | Header says "one-off (no campaign dir)"; its meta block has a `campaign:` line. | S5.4 | reported |
| 14 | `docs/articles/CANDIDATES.md` C15 hook | Calls the template-swap quality (11/19 vs 9/19) `MEASURED`; the source table tags every quality row `INFERRED (grading)`. "+47% tokens" is processed tokens (generated plus prompt); the k=1 arm hit the 3600 s cap with no review. | S6.1 | reported |
| 15 | `docs/articles/CANDIDATES.md` C6 hook | Uses only the 4-report verdict gap (Ornith 8 and 9 of 12 vs Haiku-high 12 and 11). The source also reports that on 6 reports the second grading pass tied, 14 vs 14 of 18. | S6.2 (tier A: quote both) | reported |
| 16 | `docs/articles/TOPIC-MAP.md` T10 | "~7 min per agent switch at 73k" is filed under `MEASURED`; the doc measured 52.4 s at 18k and extrapolated. | S4.1 | reported |
| 17 | `findings/quality/2026-09-02-1437-mrcr-v2-qwen38-27b-q6k.md` | Engine recorded only as master `6fdd0ac` (no b-number); the MRCR upstream commit is not recorded. The leaderboard it compares with comes from aggregator sites (Tier 2, iron rule 3); only one row is marked official. | S7.1 | reported |
| 18 | two quality docs | Reference ladders differ by task set: haiku 74 / sonnet 85 / opus 95 (1657-detailed TL;DR) vs 81 / 91 / 94 (recommendation doc). An article uses one set, never both. | S3.1, S1.2 | reported |

---

## 3. Errata a digest called fixed that are still in the docs

The problem-catalog digest marked these "verified (restated)". They are not restated in the source docs, so the
CANDIDATES §4 entries stay open.

| doc | still says | checked |
|---|---|---|
| `findings/quality/2026-07-13-1657-27b-quality-at-depth-recommendation.md` L3 (meta), L189 | "2.6–3.7× faster to a full answer" (the decode ratio) | yes |
| `findings/hipfire/2026-09-10-0100-hipfire-bench-rocm713-final.md` L20 vs L40 | verdict "1.4× at 6.4 k"; table "llama.cpp 1.7×" (497.10 vs 858.35) | yes |
| `findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md` banner | 29.0 GiB tagged `MEASURED` though no VRAM was sampled; points to a `docs/plans/` path that does not exist | reported |
| `findings/quality/2026-07-27-0000-runner-benchmark-unified.md` §4.5 | "all seven runner gates", six named | reported |

---

## 4. Tool gaps (recommendations only)

| tool | gap | needed by |
|---|---|---|
| `bench/quality/run_capture.sh` | serves only through `serve_llamacpp.sh`; no engine or base-URL mode | S3.2 (Radiance and Sly arms) |
| `bench/core/report.py` | no cold-vs-warm TTFT pair chart | S2.1 hero chart |
| `bench/core/report.py` | no log-log chart with the fit, exponent and R² in the legend | S4.1, S4.2 (iron rule 16) |
| `bench/core/report.py` | keys series by engine name, so δ 0 and δ 0.5 runs of one engine cannot be drawn apart | S5.1 |
| `bench/core/capture_engine.py probe` | unverified: can it set `presence_penalty` and record the reply hash and draft counts? | S2.2 confirm pair |
| `bench/quality/mrcr/` | no histogram step for per-row results | S7.1 visual |
| `bench/perf/kld_probe.py`, `kld_charts.py` | no long-prompt support; no KL-vs-depth chart | S7.3 |
| workers campaigns | no `results.jsonl` and no chart tool for the `summary.jsonl` ledger | S6.2 |
| hipfire campaign | its §3.1 and §3.2 tables have no committed `results.jsonl`, so no tool can chart them | S4.1, S4.2 |

`campaigns/perf/2026-07-11-2200-deep-context` has a `results.jsonl` and no SVG; `report.py` can chart it for S4.2 as is.

---

## 5. Operational files that are stale (matter for S1.1 and S6.3)

- `docs/guides/vllm/versions.md` L10 marks `sly-official` 1.8.1 as "(current)" and has no Radiance 1.17.0 row (checked), while the KLD doc and the arms-speed spec run 1.17.0.
- `stack/llama-swap/models.yaml` has no Ornith 1.5 native Radiance row; its native Radiance 27B row pins `radiance:1.11.0` and says "UNMEASURED"; the Sly comment block describes 1.6.0 numbers (reported). S6.3 needs "what is served" to match "what we recommend".
- `docs/guides/GUIDE.md` pins b9949 / b9950 and `/home/dev/models/gguf` (reported); fix only if S1.1 links to it.
- `campaigns/agentic/2026-11-01-0000-redhat191-dp-sharp-w208-blind/README.md` says "not run" (reported).

---

## 6. What the skeletons could not confirm

Each skeleton's key-numbers table carries a status per row. Rows quoted from CANDIDATES or TOPIC-MAP whose source
section was not opened are the remaining risk; the larger groups are:

- **S2:** the 1406 conversation figures, MRCR timing, the hipfire exponents and the build they ran on, the Gemma VRAM spill (in `CLAUDE.md` only; cite the campaign row first).
- **S4:** the 1535 absolute decode rates, the 1055 workload-flip rows, the 0900 and 1406 DFlash2 ratios.
- **S5:** the "~3%" luck figure of C10 §4 (the doc's summary gives ≈ 8%), the 1630 figures, the 1552 W2-08 times.
- **S6:** the "about 38%" decode cost of δ 0 (catalog only), the Haiku-manual recall figures.
- **S7:** three KLD errata known only by CANDIDATES wording; chart fit for two of the three KLD charts judged by name.

Confirm each in its source section when the article is written; that is one pass per article, not a new investigation.
