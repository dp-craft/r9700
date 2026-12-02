# Notes — s6-2 "What to hand a free local 35B-A3B worker" (draft 2026-12-01, revised 2026-12-01, condensed 2026-12-02)

## Gate

Not blocked. Tier A (`docs/analysis/series-s6-local-in-practice.md` §S6.2); every Key-number row is `quotable`. All `Before writing` checklist items are satisfied:
- `dp` prompt rule follows `2026-11-06-0930-ornith-manual.md` (`dp` appended on `data` and `code` only; `read` keeps Claude Code's prompt alone — `2026-11-23` SUPERSEDED note in `2026-11-05-0814-ornith-use-cases.md`).
- Ornith's 340k log score printed as `16, 16 and 21 of 21` across 3 runs (`2026-11-23` CORRECTED note in `2026-11-06-0930-haiku-manual.md`).
- `"mostly n=1"` and `"Ornith 1.5"` appear in the first screen (headline, standfirst, Summary, Key table).

## Locked-in owner decisions applied

- **Byline:** `Dajka Péter (dp-craft) · updated 2026-12-02 · measurements taken 2026-11-04 to 2026-11-06`.
- **Meta block:** `version: 1`, `updated: 2026-12-02`, `published: none`.
- **Disclosure:** self-purchased AMD Radeon AI PRO R9700; no affiliation with or material connection to AMD, Anthropic, Radiance, or the model publishers; independent harnesses, analysis, and articles; drafted with an LLM agent (Claude) from committed reports and campaign data, edited and approved by Dajka Péter (dp-craft).
- **Public repo:** `https://github.com/dp-craft/r9700` linked directly throughout `article.md` while keeping key values, commands, and Appendix A/B tables inline.
- **Canonical URL in `post.md`:** `https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/`.
- **Links to unwritten series articles:** replaced with plain `"forthcoming"` text (no `[...-LINK]` placeholders, no planning IDs).

## Defaults used for remaining open decisions

- **`MEASURED` declared once per section (plan §2.4):** used at the Key table lead-in and the Results lead-in (including the `2026-11-04` Radiance speed probe); `INFERRED` and `CLAIMED` tagged inline everywhere. Pending owner approval as an exception to iron rule 1 for reader-facing articles.
- **G10 (table as post image):** `post.md` carries `"no image until G10"` in `**Image:**`; `figures.md` logs F1 as `gap` — G10.
- **No `figures.json`:** plan §4 §S6.2 states `"Stays a table. Everything in this article"` and `"Until then, no chart"` (neither worker campaign has a unified `results.jsonl` or chart tool support; 3-depth speed must not be plotted as a curve).

## Verification findings (sources vs committed rows)

1. **15-pair Haiku/Ornith wall-time median (`3.9×` reported vs `3.66×` recomputed) and 17-arm vs 15-pair totals:**
   `2026-11-05-0814-ornith-use-cases.md` §Ornith vs Haiku states Haiku `max` took `1.1–12.7×` as long across 15 paired arms with a median of `3.9×`, and `78.5 min` / `2.09M` tokens across all `17` arms. Recomputing directly from `arms-haiku/ledger.jsonl` (lines 1–17) gives exact 17-arm totals of `4,711,322 ms` (`78.52 min`) and **`2,090,972` subagent tokens** (fixing the draft's `2,091,171` typo). Excluding the 2 quarantined Ornith timeouts (`docsplit.S.V1` `242,381 ms` / `128,612` tok; `classify.M.V2` `485,937 ms` / `242,576` tok), the `15` matched pairs total `3,983,004 ms` (`66.38 min`) and `1,719,784` tokens (`1.72M`) on Haiku `max` vs `1,887.8 s` (`31.46 min`) on Ornith `P0`. The 8th-of-15 middle ratio is **`docsplit.S.V3` `3.66×`** (`141.535/38.7 = 3.657`), right below 9th (`edit` `3.89×`) and 10th (`json.S.V3` `3.92×`).
2. **Reasoning share range (`41–97%` in `ornith-manual` vs `28.5–97.5%` in `summary.jsonl`; `json.V3` vs `docsplit.V3`):**
   `2026-11-06-0930-ornith-manual.md` §Speed and capacity writes `41–97% of generated tokens, 82–88% on document work`. Recomputing `reason / gen` over all 67 finished rows in `summary.jsonl` gives `28.5%` (`json.L.V3.P0`, `898/3,150`) through `97.5%` (`classify.S.V1.P0`, `37,981/38,961`). Importantly, `28.5–35.7%` applies ONLY to tool-offloaded `json.V3` (`S` `1,214/3,403 = 35.7%`, `M` `674/2,200 = 30.6%`, `L` `898/3,150 = 28.5%`; `3.8×` speedup at S from `64.9 → 17.3 s` and `13,358 → 3,403` gen tokens). Manifest scripts (`docsplit.V3`) kept reasoning share at `62.2–67.9%` across all 6 runs (`S` `4,243/6,358 = 66.7%`, `P` `66.7%`, `M` `62.2%`, `L` `64.7%`/`66.8%`/`67.9%`), speeding up `12.4×` (`480.5 → 38.7 s`) because delegating byte moves cut total generated tokens from `69,235` (`81.4%` reasoning) to `6,358`.
3. **3-session parallel speed math (`254 / 3 ≈ 85 tok/s` vs `"~100 tok/s"` in `0814`):**
   `0814` §System prompt repeats (L183) reports `254 tok/s` aggregate across 3 parallel sessions (`--max-num-seqs 3`) vs `174 tok/s` serial (`1.46×`), and loosely writes `"about 100 tokens/s"` per session. Arithmetic `254 / 3 = 84.67 ≈ 85 tok/s` per session (`INFERRED`); `prompts.md` records `79` finished arms across mixed tasks (`codeinv`, `json`, `edit`, `testgen`, `bugfix`, `docsplit`, `docreorg`, `log`, `summary`, `bugs`, `classify`, `docnotes`) spanning `7,542–172,662` (`7.5k–172.7k`) peak context.
4. **Client-clock vs server-clock rates in `1746` (`219.8 / 205.0 / 174.5` vs `219.9 / 205.4 / 175.2`):**
   In `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl`, stored `decode_tok_s` means are `219.93 / 205.40 / 175.17`, whereas `1746` prints client-clock means `(256 − 1) / (total_s − ttft_s)` and `prompt_tokens / ttft_s`. Tagged `INFERRED` from `MEASURED` row fields.
5. **Skill wrapper & `dp` prompt verified:**
   Read `/home/dev/work/dippe/skills-agents/skills/ornith/scripts/ornith.sh` and `references/prompt-dp.txt` directly: `read` uses `--tools "Read,Grep,Glob,Write"`, `data` uses `--tools "Read,Grep,Glob,Write,Bash"` + `jq`/`python3` allow-list, `code` uses `--tools "Read,Grep,Glob,Write,Edit,Bash"` + test/git/ls allow-list; `dp` (`prompt-dp.txt`) operational rules summarized in Appendix B; `rr3` (`sysprompt-rr3-operator.txt`) rules summarized in Appendix B.
6. **Radiance starter history:**
   `stack/serve/radiance/ornith_rad_mtp.sh` cited in `2207` and `ornith-manual` was renamed to `stack/serve/radiance/start_ornith_35b_vllm_rad.sh` on `2026-11-08` (commit `21b4815`). Its `2026-11-06`-era CLI flags were verified via `git show 5abbadd:stack/serve/radiance/ornith_rad_mtp.sh`.
7. **2026-11-05 `prompts.md` location:**
   Committed under `campaigns/workers/2026-11-05-0320-ornith-usecases/inputs/2026-11-05-0320-ornith-usecases/prompts.md` (`85` lines = header + 79 finished arm rows).

## Revise pass (2026-12-01) — review issues applied

- **Fact-checker (VERDICT: major — 7 must-fix + 7 should-fix): ALL 14 applied, 0 disputed.**
  1. MF1: `2,091,171` → `2,090,972` in `article.md` (Why it matters, Table A2) and `sources.md` (`#46`).
  2. MF2: Separated `json.V3` (`28.5–35.7%` reasoning share, `3.8×` speedup at S `64.9 → 17.3 s` / `13,358 → 3,403` gen tokens) from `docsplit.V3` (`62.2–67.9%` reasoning share across 6 runs, `66.7%` at S, `12.4×` speedup `480.5 → 38.7 s` because total gen dropped `69,235 → 6,358`), with `3.8×` / `12.4×` tagged `INFERRED`.
  3. MF3: Summary fixed to `code inventories at 1.0 to 35,839 tokens and .995 at 87,534`.
  4. MF4: Standfirst fixed to `three multi-report extraction sessions covering up to seven reports`.
  5. MF5: `impl` fixed to `passed 34/34 hidden tests twice in base P0 (V0 and V2), but scored 26/34 on V0.r2 and 29/34 on V1` (Key table + Results + Limits).
  6. MF6: `docreorg` fixed to `18/18 at S (8.5k, P0 and P2), 20/20 at M (15.1k, n=1), and 17, 19, and 21 of 22 across 3 reps at 25.5k (L)` (Key table + Results).
  7. MF7: `review-incident-recall` variants fixed: first `6` prompt variants (`dp`, `dps`, `sa`, `dpr`, `gr`, `gr2`) were `n=1` (`0/1`), while later `V2`/`V5`/`V6` retests were `n=3` (only `V5` got `1/3` and `rr3+V6` `2/3`).
  8. SF8: Single-stream GTT split explicitly (`32,059–32,531 MiB` / `127–300 MiB` GTT in `67` base runs vs `32,396–32,539 MiB` / `87–154 MiB` GTT in `23` `sysprompt` arms; `87–300 MiB` GTT combined).
  9. SF9: Clarified `4/8` vs Haiku `high` `8/8` (`0814` 4-report `docnotes` where `medium` did not run) plus `6/8 → 5/8` vs Haiku `high`/`medium` `8/8` on `2207`'s 4 shared reports.
  10. SF10: Added `"and the 2026-11-04 Radiance speed probe"` to Results' section-level `MEASURED` declaration.
  11. SF11: Stack line fixed to `"power cap not logged in 2026-11-05 runs"`.
  12. SF12: Why it matters fixed to specify `10.0–61.1 s on small scripted and JSON tasks (18.9 s on the 130.5k JSON log)`, reaching `76.0 s` (`codeinv.L`, `docsplit.L`), `95.1–277.7 s` (`docreorg`), and `137.8–759.2 s` (`log.L`, `bugs.M`).
  13. SF13: Summary fixed to `19 missed incidents of 32 (mostly table-buried)`.
  14. SF14: Tagged computed ratios/percentages `INFERRED` inline across Key table, Results, Why it happens, and Recommendation (`~2` per `6` notes, `3.92×`, `88.4%`/`82.1%`/`83.3%`, `28.5%`/`97.5%`, `42%`/`16–25%`, `3.8×`/`12.4×`, `1.46×`).
- **Reader reviewer (VERDICT: major — 13 items): ALL 13 applied.**
  1. Scoped `--tools "Read,Grep,Glob,Write"` to `read`-only extraction and listed working `data` (`Bash` + `jq`/`python3`) and `code` (`Edit,Bash` + test/git allow-list) flags in Recommendation #4 and Appendix B.
  2. Summarized exact `dp` (`prompt-dp.txt`) and `rr3` (`sysprompt-rr3-operator.txt`) operational rules in Appendix B and glossed `sa`, `dps`, `dpc`, `dpw`, `dpr`, `gr`, `gr2`, `rd3s`, `rd4`, `rd5`, `V5`, `V6`; updated `post.md` to `"a short task-specific prompt"`.
  3. Fixed `Haiku max` scope overclaim in Results (paired at `S` `6–8.5k`, `summary.L` `54.5k`, and `log.L` `340k`, while Haiku `high`/`medium` ran `2207` `L` `109.1k`).
  4. Paired Haiku `17` arms (`78.5 min` / `2,090,972` tok) cleanly against the `15` matched finished pairs (`66.4 min` / `1,719,784` tok vs Ornith `31.5 min` / `1,887.8 s`) with `S`/`M`/`L` duration splits.
  5. Fixed `254 / 3 ≈ 85 tok/s` (`INFERRED`) and stated the 3-session batch covered mixed tasks across `7.5k–172.7k` peak context (`79` arms).
  6. Added 4-line decoder legend above Key table (`S/M/L/X/P/HU/-`, `V0–V3`, `P0/P2/dp`, `shallow` vs `at depth`, `0–3` Opus rubric), expanded Method with `shallow` vs `at depth`, `0–3` / `0–2` / `0–5` rubric, and 1-line descriptions of all 13 tasks.
  7. Motivated `3.66×` vs `3.9×` (8th-of-15 `P0` row vs unstated pairing in `0814`) and `4 of 18` tie floor (`7 of 30` Opus shifts of `±1 pt`, `3`-pt swing on `16→14` vs `13→14`, `12–14 of 40` Haiku-Opus disagreement).
  8. Replaced cryptic Quality-table shorthand with plain-language failure categories, explicit `19 missed of 32`, `0 listed (0 valid; missed 1 at S, 6 at X)`, `3 total across 2 graders`, and glossed `"an empty value (a=)"`.
  9. Removed raw filenames (`ledger.jsonl`, `summary.jsonl`, `thinking-verify.txt`, `chat_template.jinja`, `ornith_rad_mtp.sh`, `score.py`, `grader-check/haiku/`) and `"repo rules forbid"` from main prose, and consolidated `2026-11-23` errata once in `## Corrections`.
  10. Reframed Haiku-as-grader to lead with the operational decision (`1` real critical catch, `5` false alarms, `2` real misses).
  11. Updated `post.md` to align `7 reports` (`117k`) vs `6-report` blind tie (`14 of 18`), explain why Haiku `high` wins, include `3.66×` (`38.7 s vs 141.5 s`, `3.9×` earlier) with API-latency caveat, and change `"our concise prompt"` → `"a short task-specific prompt"`.
  12. Explained `Ornith 1.5` is a `W4A8` fine-tune of a `35B-A3B` MoE model, why `npx`/`node`/`vitest` denials occurred on synthetic fixtures (allow-list + outside `node_modules` symlink), and why Radiance's boot-time KV pre-allocation explains the `--gpu-headroom-mib` trade-off.
  13. Recorded 5 cut-list candidates below (note: the task prompt summarized Reader issue #13 without pasting the verbatim 5-item list from the review; the 5 items below preserve the 4 draft candidates plus a 5th deduplication/condense pass candidate).

## OWNER items

1. OWNER: decide G10 (how decision tables like F1 become a LinkedIn post image: `table_svg` helper or 2-page PDF document post).
2. OWNER: confirm whether showing both `reported median 3.9×` and `3.66× recomputed across the 15 P0 pairs` is preferred, or check whether the original pairing script excluded/substituted one cell.
3. OWNER: confirm `Ubuntu 24.04` in the stack line (`2207`/`0814` headers record kernel `7.0.0-38-generic` without OS release; Ubuntu `24.04` is carried from `CLAUDE.md` / `s5-4` precedent).
4. OWNER: confirm `MEASURED` declared once per section in reader-facing articles (plan §2.4).
5. OWNER: decide whether a later revision should add a 4th speed depth on Ornith 1.5 (`1746` has 3 depths) or re-verify worker runs on the `2026-11-27`-promoted `radiance:2.3.0` (`images.conf`).

## Condense pass (2026-12-02)

- **Word & length delta:** `article.md` body trimmed from `6,760` words to `~3,944` words (inside target `3,500–4,200`), keeping Appendices A–C (`~3,287` words) intact (`Appendix B` line 375 updated `"used in Results"` → `"across the worker campaigns"`). `post.md` tightened from `~1,725` chars (`270` words) to `~1,582` chars (`2` hashtags, `1` canonical URL near end, zero errata jargon).
- **Cuts applied:**
  1. Removed `## Where Ornith loses or does nothing` completely.
  2. Trimmed `## Why it matters` to the `2.09M` / `78.5 min` (`17` arms) and 15-pair `1.72M` / `66.4 min` vs `31.5 min` / `0` token cost argument plus the silent-failure catch, removing repeated task duration sub-ranges.
  3. Moved `3.9×` vs `3.66×` (and `3.89×`) reconciliation purely to `## Corrections`, leaving clean `3.66×` in Summary, Method, Results, Limits, and `post.md`.
  4. Trimmed repetitive Results prose restating Key/Quality table numbers and fixed `"3 critical errors ... (~2 per 6 notes)"` to `"3 critical errors across 6 deep notes"` directly in Summary, Key table, and Quality table.
  5. Applied Cut candidates #2–#5 (`11/12 → 10/12`, `12/12 → 12/12`, `7, 11, 13` / `3–8`, secondary grader counts `28 of 38` / `28 of 40` / `21 of 40` / `23 of 30` / `38` / `30`, cross-section deduplication, and `~100 tok/s` loose prose) while preserving Key table + 4-line decoder legend, Haiku effort traps, two-mechanism explanation, Recommendation with working `read`/`data`/`code` `--tools` flags, Limits, and Appendices A–C (including `dp` prompt rules).
  6. Synced `sources.md` (removed orphaned row `#54` and orphaned numbers across `#10`, `#36`, `#46`, `#48`, `#49`, `#52`, `#53`, `#59`, `#60`, `#63`, `#65`–`#67`, `#71`, `#72`, `#74`; added `67k` and `12+` coverage), `figures.md`, and `notes.md`.
- **Check note:** `run_command` timed out waiting for user permission when attempting `date +%F && python3 docs/articles.py check docs/articles/s6-2-what-to-hand-a-free-local-model`, so `articles.py check` was not run via shell; all deterministic checks in `docs/articles.py` were audited manually against the edited files.

## Cut candidates (pre-condense log; #2–#5 applied 2026-12-02, #1 intentionally preserved)

*(Note: the revise task message referenced "the reader reviewer's 5 cut-list items" without pasting the verbatim list; items 1–4 below come from the draft pass and item 5 covers the remaining condense opportunity identified after revision.)*

1. **Appendix A full bulk tables (`A1` 67 rows, `A2` 17 rows, `A3` 9 rows, `A4` 9 rows):** can be summarized or replaced by links to the committed public files (`summary.md`, `arms-haiku/ledger.jsonl`, `2207`, `1746`) in a condense pass while keeping the Key table and body intact (~2,000+ words).
2. **Individual per-pass / shallow-vs-deep grader splits in Results (`11/12 → 10/12`, `12/12 → 12/12`, `4/8` vs `6/8 → 5/8`):** could condense to the headline 4-report gap (`8–9/12` vs `11–12/12`), 6-report tie (`14/18`), and omission/error totals.
3. **`code` allow-list denials and prompt-repeat detail (`7, 11, 13`, `3–8`, `60–111` tokens, `rd3s`/`rd4`/`rd5`/`dpr`/`gr`/`gr2`):** could condense to `"7–15 denials per impl session"` with the working `--allowedTools` pointer in Appendix B.
4. **Haiku-as-grader secondary calibration counts (`26 of 40`, `28 of 38`, `28 of 40`, `21 of 40`, `23 of 30`):** could condense to the headline operational finding (`1` real critical catch, `5` false alarms, `2` real misses) plus `26 of 40` verdict agreement and `0.30` strictness offset.
5. **Cross-section repetition of `3.66×`/`3.9×`, `1.0` mechanical task scores, and `96 → 596 → 2048 MiB` headroom details across Summary, Why it matters, Results, Haiku section, Limits, and Appendix C:** deduplicate repeated prose explanations once the Key table and Results introduce them, and trim Appendix C terms already defined inline.

## Version 2 rewrite (2026-12-02 — human-first engineering essay pass)

- **Word & length delta:** Rewrote `article.md` (`version: 2`, `updated: 2026-12-02`) to the upgraded human-first essay layout: body prose + tables cut from `3,944` words (post-condense v1) to `2,793` words (within `2,200–2,800`), while keeping `Appendix A`–`C` intact (`3,288` words, including raw Tables `A1`–`A4` and operational `dp`/`rr3` prompt rules). Tightened `post.md` from `1,599` chars (`233` words) to `1,471` chars (`224` words, `0` backticks, `0` uppercase provenance tags, `2` hashtags `#LocalLLM #ROCm`, canonical URL).
- **Screen 1 & structure:** Replaced top `Method`/`Stack`/Disclosure wall with the new title (`# What to Hand a Free Local 35B Model, and What to Keep on Claude Haiku`), subtitle, single-line byline (`*Peter Dajka · 2026-12-02 · independent, self-purchased hardware*`), 3-paragraph story intro (naming `keptn/ornith-1.5-35b-a3b-w4a8`, `Radiance 1.16.0`, `mostly n=1`, `3.66×` median / `0` vs `1.72M` Haiku tokens, silent-failure catch, checkability rule), 2-line legend, and ONE Unified Routing & Results Master Table. Structured body sections with crisp **Goal → What happened & why → Uniform table → Takeaway** flow and moved `Methodology, Hardware & Disclosures` (1-sentence `"the repository's number ledger"` policy, hardware table, full `dp-craft` Disclosure) to the bottom alongside `Practical Routing Recipe`, `Limits & Open Questions`, `Corrections`, and `Reproduce`.
- **Voice & hygiene cleanup:** Removed uppercase `MEASURED`/`INFERRED`/`CLAIMED` inline tags in body prose (replaced with plain-English `derived`, `estimated`, `vendor`, `mostly n=1`), removed backticks around ordinary numbers/counts/dates, kept zero raw JSONL filenames in body prose, and never printed literal `sources.md`.
- **Ledger & metadata sync:** Updated `sources.md` (header, added verified `.699`, `6k–55k`/`55k`, `33.2k`/`3.0k`, `~3%`, `1 pt`, `117k`; removed unprinted orphans `694`, `147,591`, `81.4%`, `8,547`, `1,214`, `4,243`, `45 s`, `7.5k–172.7k`, `40–160`, `24`, `0–2`/`0–5`/`3-point`, standalone `12`, `23` sysprompt count), `figures.md`, and `notes.md`.
- **Verification:** `python3 docs/articles.py check docs/articles/s6-2-what-to-hand-a-free-local-model` passed with exit `0` (`OK: 0 errors, 0 warnings`).
