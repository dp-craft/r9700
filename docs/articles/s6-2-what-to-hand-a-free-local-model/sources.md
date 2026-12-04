# Number ledger: S6.2, version 3 (rewrite 2026-12-03, revised 2026-12-04)

Abbreviations. `2207` = `docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md` · `0814` = `docs/findings/workers/2026-11-05-0814-ornith-use-cases.md` · `OMAN` = `docs/findings/workers/2026-11-06-0930-ornith-manual.md` · `HMAN` = `docs/findings/workers/2026-11-06-0930-haiku-manual.md` · `1746` = `docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md` · `SUM` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.jsonl` (rows keyed by `arm`) · `HAIKU` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms-haiku/ledger.jsonl` · `INC` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/review-incident-recall/README.md` · `TV` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/thinking-verify.txt` · `RAD` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl` · `V2L` = the version 2 ledger of this article (git history of this file), used only for setup facts not reopened in this pass.

"Recomputed 2026-12-03" means: computed in this pass by a script over `SUM` and `HAIKU`, or with `docs/articles.py stat` over `RAD`.

"Revise 2026-12-04" marks rows added or changed in the revision after the fact-check and the reader review. `ARMS` = the file `result.json` in the session's folder under `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms/` (one committed JSON file per session, the folder named like the row) · `HSCORE` = the file `score.json` in the session's folder under `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms-haiku/` · `DA` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/`. Figure ids changed in the revision: the JSON bars became F2 (was F4), the decode strip F3 (was F5). "Figure 2026-12-04" marks rows changed when the paired time figure was drawn later the same day: the ids moved again to reading order, time pairs F2, JSON bars F3 (was F2), decode strip F4 (was F3), and the time figure replaced the ten-row story table.

## Title, opening, short version, scope

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 1 | 32 of 35 | facts on the exact cited line, seven-report local session (117k tokens) | MEASURED | `2207` §Summary and §Results row "Ornith X" (32 / 3 / 0) | quotable | read |
| 2 | 19 of 32 / 19 / 32 / 13 listed | incidents missed in the six graded notes of the seven-report local session (the graders scored 6 of its 7 notes), of those the graders counted; 13 = incidents listed | MEASURED 19 (both passes) and 13; INFERRED 32 = 13 listed + 19 missed | `2207` §Blind quality grading, row Ornith (listed 13, missed 19 → 19); `DA/results/judge/verdicts.json` fields `incidents_total`, `incidents_missed` (fact-check 2026-12-03) | — | read; 13 + 19 = 32; revise 2026-12-04: "six of that session's seven notes" added |
| 3 | seven / 7 reports, 117k | reports and content tokens in that session (117.3k) | MEASURED | `2207` §Results row "Ornith X" (117.3k / 7) | quotable | read |
| 4 | 15 | task pairs both models finished | MEASURED | `SUM` × `HAIKU`: 17 Haiku rows minus `docsplit.S.V1` and `classify.M.V2` (local run cut) | — | recomputed 2026-12-03 |
| 5 | 31.5 minutes | sum of local session times over the 15 pairs (1,887.8 s) | INFERRED sum | `SUM` `wall_s` of the 15 `.P0` rows | — | recomputed: 1887.8 s = 31.46 min |
| 6 | 66.4 | sum of Haiku session times over the 15 pairs, minutes (3,983,004 ms) | INFERRED sum | `HAIKU` `duration_ms` | — | recomputed: 66.38 min |
| 7 | 8 and 9 of 12 / 12 and 11 | verdict scores on the same four deep reports, pass 1 and pass 2, local vs Haiku high | MEASURED | `2207` §Blind quality grading, table "Same 4 reports" (deep values) | quotable beside row 28 | read |
| 8 | 1.5 / 35 / 3 billion / 32 GB / 5.5 / R9700 | model name and size, active parameters, card memory class, Haiku version | CLAIMED (model ids, vendor spec) | `OMAN` header ("MoE, about 3B active"); `CLAUDE.md` fixpoints | — | read |
| 9 | three days | 2026-11-04 to 2026-11-06 | MEASURED (report dates) | headers of `2207`, `0814`, `OMAN`; `INC` "Written 2026-11-06" | — | read |
| 10 | 67 | finished local task sessions | MEASURED | `SUM` row count; `0814` §Summary | — | counted |
| 11 | 13 | kinds of task | MEASURED | distinct `task` values in `SUM` | — | recomputed |
| 12 | 17 | Haiku task sessions | MEASURED | `HAIKU` row count | — | counted |
| 13 | 79 / about 100 | finished sessions in the prompt repeats; all prompt-test sessions | MEASURED 79; INFERRED about 100 = 79 repeats + 23 first-pass rows = 102 | `0814` §System prompt repeats, "Throughput and memory" (79 finished arms); `0814` §Does the system prompt matter, per-arm table (23 rows, `base2` included; the fact-check counted 22) | — | read; rows counted by script; revise 2026-12-04 |
| 14 | 14 combinations | system prompt and brief combinations tried on the footnote case, build-comparison report | MEASURED | `INC` §Every variant tried on buildcmp: base; `dp`, `dps`, `sa`, `dpr`, `gr`, `gr2` (7 with one run each); `rd3s`, `rd4`, `rd5`, `rr3` on V2; base on V5; base on V6; `rr3` on V6 = 14. (`INC` opening says ten, the manuals 12; the table is the count used) | — | counted from the table; revise 2026-12-04 (was "12 variants") |
| 14a | 3 local, 6 Haiku / 2 local and all 6 Haiku graded | multi-report sessions (local S, L, X; Haiku S and L at low, medium, high) and which had notes graded blind by Opus (local S and X; Haiku high and low in pass 1, medium added in pass 2) | MEASURED | `2207` §Results (9 rows), §Blind quality grading (pass 1: 30 notes; pass 2: 40 notes); `INC` §Why some counts are out of 3 | — | read; revise 2026-12-04 |

## Section: where a script can check the result

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 15 | 10 of them / two more within 0.05 / 12 of 15 / the other three | scores of the paired sessions: 10 pairs 1.0 on both sides (`json.S.V3`, `codeinv.S.V0`, `docsplit.S.V3`, `testgen.-.V0`, `edit.-.V0`, `bugfix.-.V0`, `summary.S.V1`, `docreorg.S.V3`, `impl.-.V0`, `summary.L.V1`); `classify.S.V2` 0.9 vs 0.925 and `bugs.S.V1` 0.705 vs 0.699 within 0.05; level on 10 + 2 = 12 | MEASURED scores; INFERRED counts | `SUM` `score` of the `.P0` rows; `HSCORE` field `score` | quotable | recomputed by script 2026-12-04; figure 2026-12-04: the story table is gone, the counts are in prose, the scores in Appendix A1 |
| 15a | 18k / 340k (prose); 61.1 / 325.5, 137.8 / 186.6, 759.2 / 949.9 (Figure 2); the scores 0.897, 0.798, 0.579 against 1.0, 1.0, 0.706 (Appendix A1 only since figure 2026-12-04) | the three pairs where Haiku was ahead: `log.S.V2` (18,213 source tokens), `log.L.V2`, `bugs.M.V1`; local score and time, Haiku score and time (325,451, 186,611 and 949,907 ms) | MEASURED | `SUM` `score`, `wall_s`, `src_tokens`; `HSCORE` `score`; `HAIKU` `duration_ms`. The gap on `bugs.M` is path recall (.569 vs .941; kind accuracy .723 vs .664): `0814` §Ornith vs Haiku | — | recomputed by script 2026-12-04 |
| 16 | 131k / 88k / 55k | largest inputs: `json.L` 130,524, `codeinv.L` 87,534, `docsplit.L` and `summary.L` 54,529 source tokens | MEASURED | `SUM` `src_tokens`; `0814` §Summary | quotable | recomputed |
| 17 | 17.3 / 67.8 | JSON, small size: local `json.S.V3.P0`, Haiku 67,778 ms | MEASURED | `SUM`, `HAIKU` | quotable | recomputed |
| 18 | 10.0 / 65.7 | code inventory: `codeinv.S.V0.P0`, Haiku 65,691 ms | MEASURED | `SUM`, `HAIKU` | — | recomputed |
| 19 | 38.7 / 141.5 | document split by manifest: `docsplit.S.V3.P0`, Haiku 141,535 ms | MEASURED | `SUM`, `HAIKU` | — | recomputed |
| 20 | 40.5 / 515.2 | tests: `testgen.-.V0.P0`, Haiku 515,177 ms | MEASURED | `SUM`, `HAIKU` | — | recomputed |
| 21 | 44.8 / 174.4 | rename: `edit.-.V0.P0`, Haiku 174,430 ms | MEASURED | `SUM`, `HAIKU` | — | recomputed |
| 22 | 14.3 / 109.9 | bug fix: `bugfix.-.V0.P0`, Haiku 109,866 ms | MEASURED | `SUM`, `HAIKU` | — | recomputed |
| 23 | 18.7 / 149.5 | summary: `summary.S.V1.P0`, Haiku 149,471 ms | MEASURED | `SUM`, `HAIKU` | — | recomputed |
| 24 | 0.995 | code inventory score at 88k | MEASURED | `SUM` `codeinv.L.V0.P0` | — | read |
| 25 | 16 | deliberately broken versions (mutants) caught by the tests, 16 of 16 | MEASURED | `OMAN` §Strengths; `0814` §Summary | — | read |
| 26 | 1.06× and 12.72× (Figure 2; the prose's "1.1 and 12.7" left with the story table, figure 2026-12-04) | smallest and largest Haiku ÷ local time ratio | INFERRED | 188.353/178.3 = 1.06 (`classify.S.V2`), 515.177/40.5 = 12.72 (`testgen`); `0814` §Ornith vs Haiku prints 1.1× to 12.7× | — | recomputed |
| 27 | 3.66 (Figure 2 title and row; Corrections) | median of the 15 ratios (the prose's "about 3.7" left, figure 2026-12-04), 141.535/38.7 = 3.657 (the 8th of 15) | INFERRED | `SUM`, `HAIKU`; `0814` prints 3.9 (see Corrections and notes) | — | recomputed; neighbours 3.51 and 3.89 |
| 27a | 15 (Figure 2 title, "all 15 tasks"; prose "every one of the 15") | the paired tasks, all with Haiku slower | MEASURED count; INFERRED "all" (15 of 15 ratios > 1) | `SUM` × `HAIKU`, as row 4; ratios as row 27b | — | figure 2026-12-04: `figures.py check` prints 15 ratios, smallest 1.06 |
| 27b | Figure 2, every printed value: 30 session times (178.3 → 188.4 … 40.5 → 515.2 s) and 15 ratios (1.06× … 12.72×), and the same values in its alt text | local `wall_s` of the 15 `.P0` rows (no `rep`), Haiku `duration_ms` × 0.001, ratio Haiku ÷ local | MEASURED times; INFERRED ratios | `SUM`, `HAIKU`; `figures.json` F2 `expect` and `delta.expect`; `img/values.md` § F2 | — | figure 2026-12-04: `figures.py check` 45 of 45 printed texts match `expect`; the expect values are the independent recomputation of `notes/tmp/2026-12-04-1318-11e98bbe/07-opus-figures-tool-gaps.md` §F4 and equal Appendix A1 |
| 27c | 33k / 9k (Figure 2 row labels and alt text) | input size of the two bug-report tasks: `bugs.M` 32,824 and `bugs.S` 8,653 source tokens | MEASURED | `SUM` `src_tokens` of `bugs.M.V1.P0`, `bugs.S.V1.P0` | — | read 2026-12-04; the other labels' sizes are rows 15a (18k, 340k), 16 (55k) and 36 (6k) |
| 28 | 1.72 million / 1,719,784 | Haiku tokens over the 15 pairs | INFERRED sum | `HAIKU` `subagent_tokens` | — | recomputed |
| 29 | 9 / 20 of 21 | planted test sentences found: 9 of 9 in the seven-report session; 20 of 21 across the three local multi-report sessions (4/4 + 7/8 + 9/9) | MEASURED | `2207` §Results rows Ornith S, L, X; `2207` §Consequences 6 | quotable | read; revise 2026-12-04 (20 of 21 replaces "every time") |
| 30 | 185k | peak context of the seven-report session (185.3k), and where compaction fired | MEASURED | `2207` §Results row "Ornith X" | — | read |

## Section: reasoning and scripts

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 31 | 82 to 88% | reasoning share of generated tokens in the three multi-report sessions | INFERRED from MEASURED counts | `2207` §Results: 28,919/32,712 = 88.4%, 51,858/63,130 = 82.1%, 73,768/88,521 = 83.3%; `2207` §Consequences 4 | — | recomputed |
| 32 | 8k | JSON input at the small size (8,120 source tokens) | MEASURED | `SUM` `json.S.*` | — | read |
| 33 | 48 to 89 s / 64.9 / 48.0 / 88.6 / 65 (Figure 3 title, was Figure 2) | session time of the three sessions without a shell (`profile: read`); 65 rounds 64.9 | MEASURED | `SUM` `json.S.V0/V1/V2.P0` `wall_s`; `ARMS` `profile` = `read` for all three | quotable | recomputed; Figure 2 `expect`; profile read 2026-12-04 |
| 34 | 17 s / 17.3 | session time with `jq` and `python3` allowed (`profile: data`) and a brief that says to compute with them | MEASURED | `SUM` `json.S.V3.P0`; `ARMS` `profile` = `data` | quotable | Figure 2 `expect`; profile read 2026-12-04 |
| 35 | 13.4 / 11.4 / 18.6 / 3.4 / 13,358 / 3,403 | generated tokens of the four JSON sessions, in thousands and exact (13,358, 11,399, 18,575, 3,403) | MEASURED | `SUM` `gen` of the four `json.S` rows | — | Figure 2 `expect` |
| 35a | 37.6 / 4,620 / 86.1 / 13,588 | task-only brief with a shell allowed: `json.S.V0.P0.bdata` (37.6 s, 4,620 generated) and `docsplit.S.V0.P0.bdata` (86.1 s, 13,588 generated); default prompt, `profile: data`; ran 3 sessions at a time, so the times include waiting | MEASURED | `ARMS` (`wall_s`, `gen`, `profile`); `0814` §System prompt repeats, "Short briefs (V0)" ("The profile makes the difference here, not the prompt"); `inputs/…/prompts.md` rows `json.S.V0.P0.bdata`, `docsplit.S.V0.P0.bdata` | — | read 2026-12-04. Not in a JSONL rows file, so the figure tool cannot draw them |
| 35b | 8 of 11 / 11 tasks / on 8 | tasks (small or fixed size, default sampler, one run each) where the self-check brief V2 took longer than the task-only brief V0: bugfix, bugs, classify, edit, impl, json, summary, testgen; faster on codeinv, docsplit, log | INFERRED count from MEASURED times | `SUM` `wall_s`, briefs V0 and V2 | — | recomputed by script 2026-12-04 |
| 36 | 6k / 480 s / 480.5 / 69,235 / 6,358 | retyping without a shell: 6,029 source tokens, 480.5 s, 69,235 generated tokens (`profile: read`); the manifest run generated 6,358 | MEASURED | `SUM` `docsplit.S.V0.P0`, `docsplit.S.V3.P0`; `ARMS` `profile` | quotable | recomputed |
| 37 | 10 to 12 minutes | two retyping runs cut at 600 to 720 s | MEASURED | `0814` §Summary row "Retype a document"; `OMAN` §Weaknesses | quotable (named as cut) | read |
| 38 | 39 s | the same split through a manifest (38.7 s) | MEASURED | `SUM` `docsplit.S.V3.P0` | — | recomputed |
| 39 | 51 to 76 s | 55k-token split, three runs (51.1, 54.2, 76.0 s) | MEASURED | `SUM` `docsplit.L.V3.P0`, `.r2`, `.r3` | — | recomputed |
| 40 | 6 manifest runs | manifest splits with 0 lost lines, 6 of 6 | MEASURED | `0814` §Summary; `SUM` six `docsplit.*.V3.P0` rows, score 1.0 | quotable | read |

## Section: where nothing checks the answer

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 41 | 8 and 9 / 24 listed | incidents missed by Haiku high in its six deep notes, pass 1 and pass 2; incidents it listed | MEASURED | `2207` §Blind quality grading (Haiku high: listed 24, missed 8 → 9) | quotable | read |
| 42 | 0 of 3 / 6 of 6 / two footnotes and the summary | notes that listed the cold-start exclusion of the build-comparison report (lines 52 and 64 are footnotes, line 24 the summary caveat; counted as one item). Local: 3 notes (sessions S, L, X); Haiku: 6 notes (S and L at low, medium, high) | MEASURED | `INC` §Short answer, §Why some counts are out of 3, §What is missed | quotable | read; graded by the gate script (a cited line), not by Opus |
| 43 | 4 listed, all valid | cross-report conflicts, Haiku high, six-report session (local: 0 listed) | MEASURED | `2207` §Blind quality grading, synthesis table | — | read |
| 44 | 6 and 5 of 8 / 8 and 8 of 8 | full configuration in the notes on the same four reports, deep, Opus pass 1 and pass 2: local 6 and 5, Haiku high 8 and 8 | MEASURED | `2207` §Blind quality grading, table "Same 4 reports" (Ornith 6 > 6, 7 > 5; Haiku high 8 > 8, 8 > 8) | — | read; revise 2026-12-04: replaces the Haiku-graded 4 of 8 (`0814`), which compared different layouts |
| 45 | 340k / all 21 once, 16 of 21 twice / all 21 | error classes listed from a 339,533-token log: three local runs (16, 16, 21) vs one Haiku run at `max` effort | MEASURED | `HMAN` §Strengths (CORRECTED 2026-11-23); `0814` repeats table row `log` L V2; `HSCORE` `log.L.V2.haiku` (classes 21); `HAIKU` effort `max` | quotable | read |
| 46 | six deep notes, three errors | critical errors in the local deep notes (2 in both Opus passes, 1 found later) | MEASURED | `2207` §Summary and §Critical errors | — | read |
| 47 | 4.3 | the budget effect whose sign the note reversed | MEASURED | `2207` §Critical errors | — | read |
| 48 | 14 of 18 | verdicts over all six reports, pass 2, both models | MEASURED | `2207` §Blind quality grading (13 → 14, 16 → 14) | quotable | read |
| 49 | 2 of 3 / 0 or 1 / seven over a single run / four rules | best combination (the operator's 4-rule prompt replacing Claude Code's, brief V6) and the other 13: seven with one run each (0 of 1), six with three runs (0 of 3 five times, 1 of 3 once) | MEASURED | `INC` §Short answer and §Every variant tried on buildcmp | — | read; revise 2026-12-04 |
| 50 | 34, 26 and 29 of 34 | hidden tests passed by code written from a specification | MEASURED | `OMAN` §Weaknesses | — | read |
| 51 | 132 s / 170 s | four-report session: Haiku high and the local model, one run each (now printed in the section on checkable work) | MEASURED | `2207` §Summary and §Results (rows "Haiku high S", "Ornith S"); local time also in `DA/results/S/meta/local-timing.json` (170.4) | — | read |

## Section: settings and prompts

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 52 | 0 (temperature) / 591 / 26 | effort probe: generated tokens per reply; with thinking off | MEASURED | `TV` (five lines `gen=591`, one `gen=26`); `2207` §Consequences 3 | quotable | read `TV` |
| 53 | 285 | tokens of my system prompt | MEASURED | `OMAN` §System prompt | — | read |
| 54 | 33% / 0.02 / 9 / 17% | data tasks: fewer generated tokens, score change, tasks; 17% = fewer generated tokens pooled over all repeated tasks, the reason for the first default | MEASURED | `OMAN` §System prompt; `0814` §System prompt repeats ("generates 17% fewer tokens") | quotable | read; the per-kind split has no committed table (fact-check: uncheckable beyond `OMAN`) |
| 55 | 15% / 4 | code tasks | MEASURED | `OMAN` §System prompt | quotable | read |
| 56 | 20% / 0.05 / 12 | reading tasks | MEASURED | `OMAN` §System prompt | quotable | read |
| 57 | 33,154 / 3,026 | tokens sent before any work, as deployed and with clean flags | MEASURED | `2207` §Consequences 1 | — | read |
| 58 | 10 of 12 / 7 of 12 / 8 of 12 | conclusions, one report per session vs several (one Haiku `max` grading pass); 8 = the same one-report notes in a second Haiku grading | MEASURED | `0814` §Blind grading (10 and 7); `0814` §Does the system prompt matter, grading table row Baseline (8) and the sentence under it; `HMAN` §As a grader ("10/12 in one grading and 8/12 in another") | — | read; revise 2026-12-04 |

## Section: speed and capacity

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 59 | 219.8 / 205.0 / 174.5 (Figure 4, was Figure 3); about 220 and 175 | decode at 10k, 50k, 100k, mean of 3 requests, client clock | INFERRED from MEASURED times | `RAD` rows `ornith15-w4a8-{10000,50000,100000}`; `1746`, `OMAN` | quotable (3 depths) | Figure 3 `expect` |
| 60 | 10k / 50k / 100k / 140 / 240 / 1.16.0 / nine / 256 / 210 | depths, axis range, engine version, requests, generated tokens, power cap | MEASURED | `RAD`; `1746` header | — | read |
| 61 | 0.78 s / 18.5 s | time to first token at 10k and 100k (means 0.778 and 18.48) | MEASURED | `RAD` `ttft_s` | — | `articles.py stat` |
| 62 | 254 / 174 / 1.46 | tok/s in the prompt-test agent sessions: three parallel sessions in total vs the mean of sessions run alone; ratio | MEASURED; ratio INFERRED 254/174 = 1.46 | `0814` §System prompt repeats, "Throughput and memory" ("254 tokens/s in total against a serial mean of 174") | quotable | read; the 174 is not the 100k probe mean (174.5), the closeness is a coincidence |
| 63 | 7.4k to 9.2k | reasoning tokens left in the session per document | MEASURED | `2207` §Maximum size | — | read |
| 64 | about 100k | planned source tokens per session | INFERRED (estimate) | `2207` §Maximum size; `OMAN` §Speed and capacity | do-not-claim honoured: called an estimate | read |
| 65 | 113 MiB / 96 / 2048 / 220,000 / 220000 | free VRAM at peak on the probe; default headroom; the larger value booted once; the compaction window in the repository's settings | MEASURED (cause of the crash INFERRED); 220000 is a config value | `1746` §Consequences 6, §Legend, §Recommended config; `stack/serve/vllm/settings/settings-35b.json` line 25 and `2207` §Consequences 2 ("the repo's 220,000 window") | — | read; `2207`'s recommended config does not set the window |

## Section: Haiku, limits, setup

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 66 | 30 | fact lines malformed at low effort, six reports | MEASURED | `2207` §Results row "Haiku low L"; `HMAN` §Effort levels | — | read |
| 67 | 128,000 / four | thinking tokens without output at max effort, four times | MEASURED | `HMAN` §Effort levels | — | read |
| 68 | 26 of 40 | verdicts identical to Opus pass 2, Haiku high as grader | MEASURED | `HMAN` §As a grader | — | read |
| 69 | 0.235 / 0.05 / 4 of 18 | repeat spread of one brief (single runs); tie threshold for means over repeats; tie threshold on verdicts | MEASURED / rule | `0814` §Does the system prompt matter (".235"), §System prompt repeats ("Pair scores are arm means. A difference under 0.05 counts as a tie"), §Blind grading | — | read |
| 70 | five hours | Haiku medium ran about 5 hours after the other Haiku sessions | MEASURED | `2207` §Results note | — | read |
| 71 | 32,624 / 3600 / 31 GB / 7.0.0-38 / `cfed0f8f` / `b1017ce0e615` / 2.1.312 / 80 | setup facts | MEASURED | `2207` header; `1746` header; `CLAUDE.md` fixpoints | — | read |
| 72 | 3 draft tokens / 50.0% | draft head setting and acceptance (1522/3042) | MEASURED | `1746` §Legend | — | read |
| 73 | 262,144 / 0.95 / 20 / 1.5 / 1.0 | window and sampler | MEASURED (config) | `2207` header; `0814` header | — | read |
| 74 | 27k / 109k | content of the four- and six-report sessions | MEASURED | `2207` §Results | — | read |
| 75 | 219.9 / 205.4 / 175.2 | the engine's own decode counters, means | MEASURED | `RAD` `decode_tok_s`; `V2L` row 58 | — | carried from `V2L` (matches S5.4's method section) |
| 76 | 32,059 to 32,531 / 127 to 300 | VRAM and GTT peaks over the 67 sessions, MiB | MEASURED | `SUM` `vram`, `gtt` | — | recomputed |
| 77 | 29,239 to 29,914 | VRAM peaks in the prompt repeats | MEASURED | `0814` §System prompt repeats | — | read |
| 78 | 840 / 600 to 720 | where the excluded sessions were cut, seconds | MEASURED | `0814` §Summary, §Limits | — | read |
| 79 | 4,711,322 / 2,090,972 / 3,983,004 / 1,887.8 | Haiku totals (17 sessions), paired totals | MEASURED rows; INFERRED sums | `HAIKU`, `SUM` | — | recomputed |
| 80 | 7 to 15 | permission denials per session on code from a specification | MEASURED | `0814` §System prompt repeats; `OMAN` §Limits | — | read |
| 81 | 71 / 405 / 73 | effort probe: prompt and reasoning tokens | MEASURED | `TV` | — | read |
| 82 | 2026-11-04 / 2026-11-05 / 2026-11-06 / 2026-12-03 / 2026-12-04 | run dates, the date of the rewrite and of this revision | MEASURED | report headers | — | read |
| 83 | 8 / 2048 / 3 (launch flags) | `--max-num-seqs`, `--max-num-batched-tokens`, `--num-speculative-tokens` | MEASURED (config) | `1746` §Recommended config; `V2L` row 13 | — | carried from `V2L` |

## Appendix tables

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| A1 | Table A1, 15 rows, all cells | paired session times and scores of both models; ratio derived | MEASURED times and scores; INFERRED ratio | `SUM` (`score`, `wall_s`), `HAIKU` (`duration_ms` / 1000), `HSCORE` (`score`) | — | generated by script from the rows, 2026-12-04 (Haiku score column added) |
| A2 | Table A2, 67 rows, all cells | every finished local task session | MEASURED | `SUM`; `summary.md` beside it | — | copied from version 2 (matched there line by line) |
| A3 | Table A3, 17 rows, all cells | every Haiku task session | MEASURED | `HAIKU` | — | copied from version 2; totals recomputed |
| A4 | Table A4, 9 rows, all cells | the multi-report sessions | MEASURED | `2207` §Results | — | copied from version 2; rows compared with `2207` §Results in this pass |
| A5 | Table A5, 9 rows, all cells | every probe request; rate columns derived on the client clock | MEASURED times and tokens; INFERRED rates | `RAD`, labels `ornith15-w4a8-{10000,50000,100000}` | — | copied from version 2; times compared with `articles.py stat` values |
