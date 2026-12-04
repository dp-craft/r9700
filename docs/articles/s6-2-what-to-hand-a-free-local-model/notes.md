# Notes: S6.2, version 3 (rewrite 2026-12-03, revised 2026-12-04)

Versions 1 and 2 of these notes are in git history (`git log -- docs/articles/s6-2-what-to-hand-a-free-local-model/notes.md`). What still binds from them is under "Carried over".

## Story brief

**Reader and decision.** Someone who runs Claude Code (or another agent) with helper models and has, or is thinking of buying, a card that can serve an open model. The decision: which sub-tasks to move to the free local model, and how to notice when it fails.

**The answer in one sentence.** Route by whether a script, a test or a grep can check the result, not by size: on checkable work Ornith 1.5 matched Haiku and on single tasks was usually faster, and on complete lists, caveats and verdicts it failed without saying so.

**Headline numbers.**

| number | where from |
|---|---|
| 32 of 35 facts on the exact line, none invented, seven reports, 117k tokens | `2207` §Summary, row "Ornith X" |
| 19 of 32 incidents missed in six of the same session's seven notes (13 listed; Haiku 24 listed, 8 and 9 missed) | `2207` §Blind quality grading |
| verdicts 8 and 9 of 12 against 12 and 11 on four deep reports; 14 against 14 of 18 on six in pass 2 | `2207` §Blind quality grading |
| 31.5 against 66.4 minutes over the 15 finished pairs; median pair 38.7 against 141.5 s | recomputed from `summary.jsonl` and `arms-haiku/ledger.jsonl` |
| 48 to 89 s without a shell, 17 s with a shell and a brief that names the tool, same score; 37.6 s with a shell and the task-only brief | `summary.jsonl`, `json.S.*`; `arms/json.S.V0.P0.bdata/result.json` |
| 591 generated tokens at every effort value | `thinking-verify.txt` |
| 219.8 / 205.0 / 174.5 tok/s at 10k / 50k / 100k | probe rows, client clock |

**Arc.** I expected size to decide. Day 1 showed facts exact at 117k and verdicts weak in the same session. Day 2 showed why the fast cases are fast: reasoning is most of the output, and a tool removes it. The revision corrected the lesson here: the fast session had a shell and a brief that names the tool, and a later round showed that the shell alone removes most of the generated tokens. Then two things I got wrong or could not fix: my prompt as a default for every kind of task (wrong for reading), and the footnote the model does not list (14 combinations, still open). What follows: a routing rule, three rules for a session, and Haiku's own traps.

**Figure plan** (ids as renumbered in the revision).

| figure | question | form | data |
|---|---|---|---|
| F1 hero | what goes where, and what decides | Mermaid decision path | none encoded |
| F2 (was F4) | what changes session time on one task | `paired_bars`, two panels | `summary.jsonl`, `json.S`, four sessions; the row labels name the shell state |
| F3 (was F5) | how fast is one session at depth | `dot_strip` | probe rows, 3 depths |
| F4 (gap, was F3) | local against Haiku time per task | `dumbbell_pair` or `paired_bars` | two files with different fields; the tool cannot pair them (see figures.md). No line in the article |

The old F2 (a chain of eight boxes for the three days) was cut; a four-row scope table replaced it. Sections without a data figure carry a small table: the ten pairs with both scores, shell against brief on two tasks, the failure comparison with its graders, the prompt effect per kind of task, Haiku's effort levels, the routing table.

**Parked in the appendix.** All 67 local sessions, all 17 Haiku sessions, the 15 pairs with ratios, the multi-report sessions, every probe request, the engine flags, the three tool lists, the effort probe.

**Interesting but unused (the owner can overrule).**

- Haiku as a grader in detail: field-by-field agreement with Opus, false alarms and misses (`HMAN` §As a grader, `2207` §Haiku as a third grader). The story keeps one sentence.
- The reasoning share per task (28.5% with a tool on JSON up to 97.5% on grouping) and the two sessions where reasoning ate the whole output limit (`0814` §What decides).
- Bug triage in detail: labels as good as Haiku's (kind .795 vs .718), paths much worse (.756 vs .969). The story has only "draft only; paths with grep".
- Sorting sections into topic files (placement 17, 19, 21 of 22 at 25.5k) and grouping documents (cut at 840 s).
- The lower-temperature sampler preset (no clear benefit in 7 single-run comparisons). The revision removed its one clause from the summary, since the body never discussed it; it is in Appendix A's row names only.
- The code allow-list denials (7 to 15 per session) and the wider list that was tested and not applied. Appendix B has one sentence.
- The session-size formula (content + 9.2k × documents + 3.8k + about 8k ≤ about 187k) and its table. The story has the estimate of about 100k only.
- Radiance's KV pool at boot (992,288 tokens) and the headroom arithmetic. Side note and Appendix B only.
- The scorer bugs found on the way (multi-line fact lines accepted, 35 instead of 34 tests, the footnote gate).

## Defaults used for open owner decisions

- Data access: the repository is linked as `github.com/dp-craft/r9700` (owner decision carried from version 1).
- Disclosure: a `## Disclosure` section at the bottom, stating that an LLM agent drafted from the owner's reports and the owner edited and owns the text.
- Post image: the hero is a Mermaid diagram, so the post says "no image" until the publish step renders it.

## Carried over from versions 1 and 2

- Byline format and the public repository link.
- The setup facts not reopened in this pass (power cap not logged on 2026-11-05, the engine's own decode counters 219.9 / 205.4 / 175.2, the launch flags and tool lists in Appendix B, which version 1 verified against `ornith.sh` in the skills repository and against `git show 5abbadd:stack/serve/radiance/ornith_rad_mtp.sh`). The ledger marks these `V2L`.
- Appendix tables A2 to A5 are copied from version 2 unchanged, apart from plain-word column names in A5.

## OWNER items

1. OWNER: the median of the 15 time ratios is 3.66 from the committed rows (the fact-check of 2026-12-03 confirmed it and could not reproduce 3.9 with any natural variant). The source reports still print the old value and need a dated CORRECTED marker: `docs/findings/workers/2026-11-05-0814-ornith-use-cases.md` §Ornith vs Haiku ("median 3.9×") and its meta takeaway, `docs/findings/workers/2026-11-06-0930-haiku-manual.md` §Weaknesses ("median 3.9×"), `docs/findings/workers/2026-11-06-0930-ornith-manual.md` meta takeaway and opening ("about 4×"). The skeleton's teaser angle ("four times faster on the median task") should not be reused. The article prints 3.66 (Figure 2's title, since 2026-12-04; before that "about 3.7 times" in prose) and records the difference under Corrections; this pass did not edit the reports (fact-check issue 16).
2. OWNER: the OS release is left out of the setup table (CLAUDE.md does not pin it; version 2 printed Ubuntu 24.04 from memory of another article).
3. SETTLED 2026-12-04 (the tool was extended; the figure is now Figure 2, see the dated line at the end). Was: OWNER: F4, the paired time figure (15 pairs), needs a tool change or a committed paired rows file (figures.md has the `NEW:` line). The reader review asked for it as the picture of the main speed result. The article now has no placeholder for it; the ten-pair table and Appendix A1 carry the values.
4. OWNER: the title's second number (19 of 32) is a derived sum of the graders' counts (13 listed + 19 missed). Two limits the method section now states: the graders scored six of that session's seven notes, and the committed grading files do not say whether planted test sentences were counted among the listed incidents (if they were, the real share missed is higher, not lower). If a measured-only title is preferred: "Free local model: 32 of 35 facts cited exactly at 117k tokens, verdicts 8 of 12".
5. OWNER: the title changed in the revision from "… 19 of 32 incidents missed" to "… 19 of 32 recorded problems missed" (the reader review: "incidents" means nothing in a first line). It has 15 words, one over the standard's "about fourteen". The folder slug still says "what-to-hand-a-free-local-model".
6. OWNER: the story has about 3,020 words of prose; the standard asks for 1,500 to 2,500. The rewrite had 2,397. The revision added the shell-against-brief table and its reading, the Haiku scores, the grader column, the definition of an incident and the "not priced" limit. `## Cut candidates` lists what a condense pass could take out.
7. OWNER: no price is printed. The committed Haiku ledger holds one `subagent_tokens` total per session (1,719,784 over the 15 pairs) with no split into input, cached and output tokens, and power was not logged on the day of the task sessions. If a money figure is wanted, it needs that split (from the transcripts) and a dated published price.
8. OWNER: `local-agent.sh` is named in the recommended command and is not in this repository (`git log` has no such path; the report cites `clients/local-agent/local-agent.sh`). The article says so and describes what it does from the report. Publish the wrapper or replace the command with a plain `claude -p` call you have verified.
9. OWNER: the task-only sessions with a shell (`json.S.V0.P0.bdata`, `docsplit.S.V0.P0.bdata`) exist only as per-session `result.json` files and as rows of `inputs/2026-11-05-0320-ornith-usecases/prompts.md`; the JSONL of the prompt tests is under `tmp/`. With a committed rows file the JSON figure (Figure 3 since 2026-12-04) could show them as a fifth row.

## DISPUTED

None. Two fact-check details were applied with a different count than the review gave, both from the cited source:

- Issue 7 suggested "every other scored 0 or 1, most over three runs, seven over a single run". The table in the incident-recall review package has 13 other combinations: seven with one run and six with three runs. The article says "seven of them over a single run" and makes no "most" claim.
- Issue 15 gave the first prompt pass as 22 sessions. The per-arm table of `0814` §Does the system prompt matter has 23 rows (`classify.S.V2.P0.base2` included). The article prints "about 100" (79 + 23 = 102; with 22 it is 101).

## Could not verify

- The per-kind effect of my system prompt (33% / +0.02 / 9 tasks; 15% / tie / 4; 20% / −0.05 / 12) is stated in the Ornith manual only; no committed table splits the repeats by kind of task (fact-check: uncheckable). The pooled value (17% fewer tokens, a tie on score) is in `0814`.
- Haiku's wall times on the multi-report sessions (132 s and the others in Appendix A4) exist only in the report; the committed usage files hold no duration.
- The earlier effort probe with low, medium, xhigh and an invalid value is described in `2207` §Consequences 3 only; the committed probe file is the later one. Appendix B now says so.
- "Each session is slower" with three in parallel rests on the report's "about 100 tokens/s per session". The article prints neither number. The serial mean of 174 tok/s is the report's figure; the mean of the `rate` field over the 67 serial rows is 170.0, so I could not reproduce 174 exactly and the article says only "a mean of 174 for sessions that ran alone", as the report does.
- The Haiku context at session start ("far more context") is from `2207` §Consequences 11 (43.7k against 3.0 to 3.8k); the story gives no number.
- Appendix B's tool lists point at a script outside this repository; not reopened.
- What `local-agent.sh` does is taken from the reports (`2207` header and §Consequences 1 and 9, the review package's setup table), not from the script.

## Review issues not applied, and why (revise 2026-12-04)

- Reader issue 1 asked to render the paired time figure. The figure tool cannot draw it (two files, different fields and units, no shared label), and nobody draws a data figure by hand. The placeholder line left the article; the gap stays in figures.md as F4.
- Reader feed pass: "one number for the speed claim would help". The post rule allows two numbers, and both are used by the claim (32 of 35). Not added.
- Reader issue 15 asked for a rough dollar figure labelled inferred. Not printed, by the main session's decision: the sources hold no token split and no price. The limits section says what was measured.
- Reader cut list: Figure 2 (old numbering) is cut. Appendix A2, A4, the row-name paragraph and the sums line of A3 stay; they are under `## Cut candidates`.

## Inconsistencies found in version 2 (against its sources or within itself)

1. **Speed direction on the judgement tasks was missing.** Version 2 presented the local model as faster throughout ("cut median wall time 3.66×"). On the multi-report sessions Haiku at high effort was faster: 132 against 170 s on four reports, 209 against 375 s on six (`2207` §Summary). Version 3 says so.
2. **"3 critical errors (2 Opus, 1 Haiku)" read as three notes.** The source gives three errors across six deep notes and does not say they sit in three different notes. Version 3 says "the six deep notes carried three errors".
3. **"3 nearby X" / "misses sat next to composite numbers".** The source says the three wrong-line facts are composite values such as `+1.94/+1.69`, "not misplaced numbers". "Nearby" was version 2's reading. Version 3 uses the source's wording.
4. **Conflicts cell "1/1 S, 4/4 L" against "0 conflicts".** Correct, but version 2 also printed "X rec 1/3" and "missed 1 S, 6 X" in one cell without saying these are grader counts of conflicts the syntheses should have found. Dropped from the story.
5. **Config "4/8, 6/8→5/8" mixed two gradings.** 4 of 8 is the Haiku-graded single-document run in `0814`; 6 → 5 of 8 is the Opus-graded multi-report run in `2207`. Version 3 prints 4 of 8 against 8 of 8 only and names the four reports.
6. **"10/12 vs 7/12" was printed without its grader.** It is one Haiku grading pass (`0814` §Blind grading), not the Opus passes. Version 3 says "graded by Haiku".
7. **Effort probe values.** Version 2 listed "low, medium, high, xhigh, and an invalid value" beside the counts 71 / 591 / 405. The committed probe file holds default, none, minimal, high and xhigh; the report states the other values gave identical counts without printing them. Version 3 separates the two statements.
8. **"6 of 6" manifest runs** was attached to the 55k size in places; it is 6 runs across 6k to 55k. Fixed.
9. **Free VRAM on the probe**: version 2 printed 113 MiB free as if at load; the source has 232 MiB free at load and 113 MiB at peak. Version 3 prints the peak value and says "at peak".
10. **Ubuntu 24.04** in the setup table had no source in the cited reports. Removed.
11. **The check result recorded for version 2** ("OK: 0 errors, 0 warnings") is from before the readability gate existed; under the current check version 2 fails with 43 errors.

## Numbers that changed against version 2

No measured value changed. Changed in print:

- Median ratio: "3.66×" → "about 3.7 times" in the story (3.66 in Corrections and the ledger).
- Generated tokens of the JSON briefs: 13,358 / 3,403 → 13.4 / 3.4 thousand (Figure 4), with 11.4 and 18.6 added.
- Error classes cell: "16, 16, 21 of 21" → "21 of 21 once, 16 twice" (same runs, a cell limit).
- New in print: 132 s and 170 s (four-report session times), 0 or 1 of 3 (other footnote variants), 18.5 s rounded from 18.48, 0.995 (was .995), 13 kinds of task.
- Removed from print: several dozen secondary values (reasoning shares per task, grader agreement counts, path recall, the sampler preset scores, KV pool and headroom arithmetic, Haiku token counts per effort level, the capacity formula). They remain in the source reports; the ledger rows for them are gone.

## Changed in the revision of 2026-12-04 (numbers and claims)

- The speed lesson: "a brief that moves the exact work into a script" became "a shell with `jq` and `python3`, together with a brief that says which tool computes". The first three JSON sessions ran without a shell (`profile: read`), the fourth with one (`profile: data`). New in print: 37.6 s and 4,620 tokens (JSON, task-only brief with a shell), 86.1 s and 13,588 tokens (split, same), 480.5 s, 69,235 and 6,358 tokens, 65 (Figure 2 title, rounds 64.9).
- "Planted incidents … it finds every time" became "20 of 21 times".
- One report per session: 10 against 7 of 12 now comes with the second grading of 8 of 12; "did more than any prompt" is gone.
- Configuration row of the failure table: the Haiku-graded 4 of 8 against 8 of 8 became the Opus-graded 6 and 5 of 8 against 8 and 8 of 8, on the same four reports.
- Incidents row: "19 of 32" against "8 or 9" became "13 listed, 19 missed" against "24 listed, 8 and 9 missed".
- "12 variants" became "14 combinations"; "0 or 1 of 3" became "0 or 1, seven of them over a single run".
- "79 more sessions to test prompts" became "about 100", with 79 named as the repeats.
- New: Haiku's scores (story table and Appendix A1), "level on 12 of 15", the three pairs where Haiku scored higher (0.897, 0.798 and 0.579 against 1.0, 1.0 and 0.706), "8 of 11" self-check sessions slower, "17% fewer tokens" pooled, the 220,000 compaction window named as the repository's setting.
- Removed from print: "69k" (now 69,235 in the table), the sampler clause, the six-report session times.
- The prompt decision: "after one round" became "after a round of repeats"; the Corrections paragraph follows.

## Do-not-claim, checked item by item

- Re-checked after the revision, 2026-12-04. New text that touches the list: "on the last three Haiku scored higher" is one run per side, and the limits section now says a single-run gap under 0.235 is not a finding by itself; the log gap is backed by three local runs (16, 16 and 21 of 21 classes).

- A ranking from single runs: none; the opening, "What I did not measure" and the summary say most settings ran once.
- "Matches Haiku on judgement": not claimed; the four-report gap is printed.
- "Loses on all verdicts": not claimed; the six-report tie is printed in the same section and in the summary.
- Speed beyond 100k or as a curve: three depths, no fit, said in the caption and the limits.
- Ornith 1.0 or coding quality: named as not covered.
- Haiku wall times as engine speed: the "fair race" paragraph and the limits say API latency and effort setting.
- Thinking off as safe: "I have not tested what it does to quality, so I leave it on."
- Capacity of about 110k / 7 documents as measured: the article prints "my estimate" and about 100k.

## Readability warnings kept

None. The check prints `OK: 0 errors, 0 warnings` (2026-12-04). Not checked by the script: the story length (see OWNER item 6).

## Tool observations (nothing changed in any tool)

- `figures.py` reads rows that have no `label` when x is `group` and the series uses `"label_prefix": ""`. That is how F2 reads `summary.jsonl`, whose rows are keyed by `arm`. It works and is not documented in the guide.
- In `paired_bars` with one series, `"short_labels": {"<series name>": ""}` removes the series label that otherwise repeats under every row. It works and is not documented.
- A footer that names `INFERRED` replaces the automatic key "dashed or hollow marks = derived (computed, not measured)"; F3 uses that to say "rates are derived from the request times".
- The tool reads JSONL rows only. Sessions stored as one `result.json` each (the prompt tests of this campaign) cannot enter a figure.

## Cut candidates

1. The speed section ("One card decodes at about 220 tok/s …", about 230 words and Figure 3) answers a second question. It could become two sentences in "What to run" with the figure in the appendix.
2. The Haiku section ("Haiku has its own traps") could shrink to one sentence in "What to run"; its table would move to the appendix.
3. In the section on prompts, the clean-session and one-report-per-session paragraphs (about 110 words) could move to "What to run" as one sentence each.
4. Appendix A2 (67 rows, 12 columns) could be replaced by a link once the repository is public; the row-name paragraph above A1 goes with it (reader review).
5. Appendix A4 is wide and uses the repository's row names (Ornith S, L, X); it could keep only the fact and planted-sentence columns (reader review).
6. The sums line above A3 repeats two story numbers in exact form (reader review); it is what the ledger rows 5, 6, 28 and 79 point at, so removing it means removing those exact values from print.

## Stale derivatives

The files under `publish/` (`hn.md`, `x-thread.md`, `reddit-factsheet.md`, `syndication-devto.md`, `community-hf-gh.md`) were made from version 2 and still carry its title, structure and numbers (for example the "3.66×" headline). Neither the rewrite nor this revision touched them; they need regenerating by the publish step before any use.

## Re-check 2026-12-04 (main session)

- The restricted re-check (`notes/tmp/2026-12-03-1324-bc427042/14-fable-facts-s6-2-recheck.md`, verdict minor) found no wrong
  value and seven wording points; all seven were applied as sentence edits in `article.md` (scope table row, the three
  single-run gaps, Figure 2 caption, the failure table's note, the footnote combination, the order of the prompt
  analysis, the third grader's effort, "Three rules I keep", "no energy figure for those sessions"). No number was
  added that the ledger does not already hold (23 first-pass sessions: row 13; 0 of 3: row 49).
- Length: the owner made the 2,500-word range a guide (2026-12-04), so the planned condense pass was dropped.

## Figure added 2026-12-04 (later the same day)

- 2026-12-04: the paired time figure (15 pairs, local against Haiku, sorted by ratio, title with the 3.66 median) was drawn with the extended `figures.py` and embedded as Figure 2 in the checkable-work section, replacing the ten-row story table (scores now in prose as counts and in Appendix A1; the prose ratio range "1.1 and 12.7" and "about 3.7" left with it); the JSON bars became Figure 3 and the decode strip Figure 4; ledger rows 15, 15a, 26, 27, 33, 59 updated and 27a to 27c added; no phone variant (seven rows do not fit `feed-4x5`); the post's image note now names Figure 3 as the fallback.
