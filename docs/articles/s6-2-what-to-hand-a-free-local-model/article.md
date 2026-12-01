<!-- article
id: S6.2
version: 1
updated: 2026-12-01
published: none
skeleton: docs/analysis/series-s6-local-in-practice.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# What to hand a free local 35B-A3B worker: script-checkable jobs to Ornith 1.5 on one AMD R9700, complete lists and final verdicts to Haiku

**Across 67 finished use-case sessions and three multi-report extraction sessions covering up to seven reports (mostly n=1 per arm), Ornith 1.5 35B-A3B on native Radiance 1.16.0 matched a cloud subagent wherever a script, test suite, or `grep` verifies the output, with zero API token spend. For exhaustive lists, footnoted caveats, prose path scraping, retyping, and unreviewed verdicts, it missed items or made reversed-sign errors that still require Haiku or human review.**

Dajka Péter (dp-craft) · revised 2026-12-01 · measurements taken 2026-11-04 to 2026-11-06

**Stack as of the measurements.** AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB class; 32,624 MiB reported), 210 W board power cap (`MEASURED`, hwmon `power1_cap` on 2026-11-04; power cap not logged in 2026-11-05 runs), PCIe link 8 GT/s x16 (slot-limited), CPU governor `powersave`, 31 GB RAM, 4.7 GiB swap · Ubuntu 24.04, kernel `7.0.0-38-generic` · local engine `stilldeadcode/radiance:1.16.0` @ `sha256:b1017ce0e615…` (native `.rad` container, not vLLM) serving `keptn/ornith-1.5-35b-a3b-w4a8` @ `cfed0f8f` (a `W4A8` quantized fine-tune of a 35B mixture-of-experts model, ~3B active parameters per token, 4-bit experts, FP8 activations; a different checkpoint and engine from the July `Ornith-1.0-35B` GGUF) · `--max-model-len 262144`, `--kv-cache-dtype fp8`, `--num-speculative-tokens 3` (built-in multi-token prediction head, K=3, 50.0% accepted), `--max-num-batched-tokens 2048`, default sampler `P0` (`--temp 1.0 --top-p 0.95 --top-k 20 --presence-penalty 1.5`, `min_p 0.00` in server log), thinking on (`enable_thinking: true`), `--max-num-seqs 3` in worker repeats and `8` (`--gpu-headroom-mib 96`) in the speed probe · Claude Code `2.1.312` headless via `local-agent.sh` (clean flags, `MAX_TURNS=80`, auto-compact window `180,000` on run `L` by mistake vs `220,000` on `X`) and `ornith.sh` (`read`, `data`, `code` permission profiles) · remote comparator `claude-haiku-5-5` as Claude Code `general-purpose` subagents at effort `high`, `medium`, `low` (2026-11-04) and `max` (2026-11-05). Note: Radiance `1.16.0` has since been superseded in our pin file (`2.3.0`, 2026-11-27); these worker suites have not been re-run on `2.3.0`. Full commands in Appendix B.

> **How this was written.** Hardware: self-purchased AMD Radeon AI PRO R9700; no affiliation with or material connection to AMD, Anthropic, Radiance, or the model publishers. All benchmark harnesses, analysis, and articles are independent work by the author. Drafting: an LLM agent (Claude) drafted this article from the author's committed benchmark reports and campaign data; the measurements, the analysis decisions, and the conclusions are the author's, edited and approved by Dajka Péter (dp-craft). Data: the full benchmark repository is public at [dp-craft/r9700](https://github.com/dp-craft/r9700), including the [document-analysis campaign](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku) and the [use-case campaign](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases).

## Summary

Across seven benchmark reports totalling 117.3k content tokens (single run per session size, mostly n=1 across all worker arms), Ornith 1.5 35B-A3B on native Radiance 1.16.0 placed 32 of 35 extracted numbers on the exact cited line, fabricated 0 numbers, and caught 9 of 9 planted incidents at 185.3k peak context. Across 67 finished use-case sessions, it scored reliably on script-verified work (JSON queries at 1.0 to 130,524 tokens, code inventories at 1.0 to 35,839 tokens and .995 at 87,534, document splits with 0 lost lines in 6 of 6 runs to 54,529, and test generation killing 16 of 16 mutants) while costing zero API tokens and finishing 15 paired tasks 1.1× to 12.7× faster in wall time than remote Haiku `max` (reported median 3.9×; 3.66× recomputed across the 15 default `P0` pairs, `INFERRED`, including Haiku's remote API latency). Judgement and completeness did not match that floor: blind Opus grading across two passes scored Ornith 8/12 and 9/12 on four reports at depth versus Haiku `high`'s 12/12 and 11/12, though pass 2 tied them at 14 vs 14 of 18 across all six reports while Ornith still had 19 missed incidents of 32 (mostly table-buried) against Haiku's 8–9 and made 3 critical errors across 6 deep notes. Route work a script, test suite, or `grep` can verify to Ornith 1.5 locally, and keep exhaustive lists, footnoted caveats, prose path extraction, retyping, and unreviewed verdicts on Haiku `high` or human review.

## Key table: where a free local 35B-A3B worker is good enough, and where it is not

All cells are `MEASURED` unless tagged; most arms are single runs (`n=1`). Treat score gaps under `0.05` and blind verdict gaps under `4 of 18` as ties.

- **Sizes:** `S` = small (`6k–27k` tokens; `4` reports in doc-analysis), `M` = medium (`15k–151k`), `L` = large (`25k–340k`; `6` reports), `X` = extra-large (`117.3k` / `7` reports), `P` = preamble doc (`8.6k`), `HU` = Hungarian (`6.6k`), `-` = small code fixture.
- **Briefs:** `V0` = task + format only; `V1` = added classification/note rules; `V2` = added validation or `grep`/table-search step; `V3` = offloaded computation (`jq`/`python3`) or line-range manifest script.
- **Samplers & profiles:** `P0` = default sampler (`temp 1.0`, `presence_penalty 1.5`); `P2` = coding sampler (`temp 0.6`, `presence_penalty 0`); `dp` = 285-token reasoning/delivery prompt appended on `data` and `code` profiles only (`read` keeps Claude Code's prompt alone).
- **Depth & rubric:** `shallow` = `S` (`4` reports read alone) vs `at depth` = the same `4` reports read at the end of `L` (`6` reports) or `X` (`7` reports). Blind Opus `VERDICT` scores `0–3` per report (`0` = wrong/unsupported, `3` = accurate conclusion with key caveats; summed to `/12` for 4 reports or `/18` for 6).

| Job | Verdict | Evidence (with n) | Source |
|---|---|---|---|
| JSON / JSONL queries via `jq` or `python3` (to 131k) | ✓ Use | Score `1.0` at S (`8.1k`), M (`40.5k`), L (`130.5k`); `17.3 s` vs Haiku `max` `67.8 s` at S (`n=1` per size; `48.0–88.6 s` without tool offload at S) | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary; `json.*.V3.P0` |
| Python code inventory (to 88k) | ✓ Use | `1.0` at S (`7.6k`) and M (`35.8k`), `.995` at L (`87.5k`); `10.0 s` vs Haiku `max` `65.7 s` at S (`n=1` per size) | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary; `codeinv.*.V0.P0` |
| Document splitting via manifest (to 55k) | ✓ Use | `0` lost lines in `6 of 6` runs (`S`, `P`, `M`, `3 × L` at `54.5k`); `38.7 s` vs Haiku `max` `141.5 s` at S (`n=3` at L, `n=1` elsewhere) | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary; `docsplit.*.V3.P0` |
| Topic sorting via manifest (to 25.5k) | ✓ Use (review placement >15k) | Content intact `6 of 6`; placement `18/18` at S (`8.5k`, `n=2`: `P0` and `P2`), `20/20` at M (`15.1k`, `n=1`), then `17, 19, and 21 of 22` at L (`25.5k`, `n=3` reps) | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary; `docreorg.*.V3.*` |
| Unit tests, renames, clear bug fixes | ✓ Use (run the tests) | Tests `1.0` (`16 of 16` mutants killed, `40.5 s` vs Haiku `515.2 s`, `n=1`; a later `dp` repeat scored `0.0` when `vitest` was blocked by the `code` allow-list); rename `1.0` (`44.8 s`, `n=1`); bug fix `1.0` (`14.3 s`, `n=1`) | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary & §System prompt repeats |
| Line-cited fact extraction & planted incidents (to 117k / 7 docs) | ✓ Use (spot-check key numbers) | Exact cited line `20/20` (S), `30/30` (L), `32/35` at X (`117.3k` tokens, `3` composite values on wrong line, `0` fabricated); `9/9` planted incidents at `185.3k` (`n=1` per size) | [Doc-analysis report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) §Summary & §Results |
| Fixed-form summaries & single-doc notes | ⚠ Review | Summary numbers `1.0` (`6k–55k`), conclusions `2–3 of 3` (`n=1`–`2`); 1-doc notes `10/12` vs `7/12` multi-doc (`n=1`), config `4/8` vs Haiku `high` `8/8`, `3` critical errors total across `6` deep notes (`2` in Opus passes, `1` in Haiku check; `~2` per `6` notes, `INFERRED`) | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary; [Ornith manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-ornith-manual.md) §Weaknesses |
| Code from a spec & bug-text classification | ⚠ Draft only | Spec code `34/34` twice in base `P0` (`V0`, `V2`), `26/34` (`V0.r2`), and `29/34` (`V1`) hidden tests (one `dp` repeat scored `.824` and wrote a parser that hung infinitely on an empty `a=` input); bug text `.705` S / `.579` M (`n=1`–`3`), kind `.795/.723` beat Haiku `.718/.664`, paths `.756/.569` trailed `.969/.941` | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary & §Ornith vs Haiku |
| Deep verdicts, same 4 reports vs all 6 reports | ✕ Avoid unattended | Same 4 deep reports: Ornith `8/12, 9/12` vs Haiku `high` `12/12, 11/12` (2 blind passes). All 6 deep reports: Ornith `13 → 14` vs Haiku `high` `16 → 14` of `18` (pass 2 tied at `14`, `n=1`) | [Doc-analysis report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) §Blind quality grading |
| Exhaustive lists, table-buried incidents, conflicts | ✕ Avoid | `340k` log classes: Ornith `16, 16, and 21 of 21` (`n=3`) vs Haiku `21/21` (`n=1`); `19` missed incidents of `32` (`13` listed) in `6` deep notes vs Haiku `8–9` (`24` listed); footnoted exclusions `0/3` vs Haiku `6/6` (first `6` prompt variants `n=1` scored `0/1`; later `n=3` retests reached `1/3` on `V5` and `2/3` on `rr3+V6`); `0` listed conflicts (`0` valid; missed `1` at S, `6` at X) vs Haiku `1/1` (S), `4/4` (L) | [Haiku manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-haiku-manual.md) §Strengths; [Incident review](https://github.com/dp-craft/r9700/blob/main/campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/review-incident-recall/README.md) |
| Retyping or rewriting document prose | ✕ Avoid | One clean `6k` (`6,029`-token) run took `480.5 s` (`69,235` generated tokens); `2` more retyping runs timed out at `600–720 s` (quarantined); Haiku `max` finished in `242.4 s`, no loss (`n=1`) | [Use-case report](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) §Summary & §Limits |

## Why it matters: one 117k reading batch vs 2.09M cloud subagent tokens

Suppose an agent workflow needs to scan seven benchmark reports (`117.3k` tokens) for cited metrics and file paths, or query a `130.5k`-token JSON log for counts. Sending all seventeen standalone worker tasks to remote `claude-haiku-5-5` at `max` effort consumed `78.5 min` (`4,711,322 ms`) of total remote runtime and `2,090,972` (`2.09M`) subagent tokens across the full Haiku run ledger. Two of those tasks (`6k` prose retyping and `67k` document grouping under an `840 s` timeout) did not finish on Ornith and were quarantined. Across the `15` matched pairs where both models finished, Haiku `max` spent `66.4 min` and `1,719,784` (`1.72M`) tokens (`INFERRED` sums of the 15 matched ledger rows), while running `Ornith 1.5` locally on one 32 GB R9700 cost zero API tokens and finished the same `15` default `P0` runs in `31.5 min` (`1,887.8 s` total, `INFERRED` sum: `10.0–61.1 s` across `codeinv.S`, `bugfix`, `json.S`, `summary.S`/`L`, `docsplit.S`, `testgen`, `edit`, and `log.S`; `124.5–228.7 s` across `docreorg.S`, `log.L`, `impl`, `classify.S`, and `bugs.S`; and `759.2 s` on `bugs.M`). On the larger unpaired `M`/`L` tasks Ornith ran alone, it finished in `18.9 s` (`130.5k` JSON), `76.0 s` (`87.5k` code inventory), `51.1–76.0 s` (`54.5k` splits), and `95.1–277.7 s` (`15.1k–25.5k` topic sorting).

The catch is silent failure. Because `Ornith 1.5` produces clean, formatted Markdown and cites real numbers without fabricating them, it looks finished even when it skipped table-only errors, dropped a footnoted exclusion, inverted a minus sign, or spent ten minutes thinking while copying a 6k file. We ran two worker campaigns on `2026-11-04` and `2026-11-05` to separate the jobs where a deterministic check makes `Ornith 1.5` safe from the jobs that need Haiku or human judgement.

## Setup

Both worker campaigns ran on one R9700 (`32,624 MiB` VRAM, kernel `7.0.0-38-generic`) running `stilldeadcode/radiance:1.16.0` serving `keptn/ornith-1.5-35b-a3b-w4a8` (a `W4A8` quantized fine-tune of a 35B mixture-of-experts model with ~3B active parameters per token). Native Radiance is a standalone binary container using `.rad` weights (`19.74 GiB` for Ornith 1.5, per the versions log) and built-in multi-token prediction (`MTP`, 3 draft tokens per step), not vLLM.

`Ornith 1.5` is a different checkpoint and runs on a different engine than `Ornith-1.0-35B` (`GGUF`, `llama.cpp`, July quality tests). Nothing in this article tests `Ornith-1.0-35B` or measures `Ornith 1.5` on a TypeScript TDD coding suite (forthcoming).

Claude Code `2.1.312` drove the local model as a headless CLI client (`local-agent.sh` in the 2026-11-04 document-analysis benchmark, then the `ornith` skill wrapper `ornith.sh` with `read`, `data`, and `code` permission profiles in the 2026-11-05 use-case suite). Remote baselines ran through Claude Code's `general-purpose` subagent tool against `claude-haiku-5-5` at `low`, `medium`, `high`, and `max` effort. Exact server flags, profile tool allow-lists, operational prompt rules, and probe parameters are in Appendix B.

## Method

### Workloads and task briefs

1. **Multi-report extraction and blind grading (2026-11-04).** Nested fixtures built from real repo benchmark reports with fictional planted incidents (`needles`) for lower-bound recall checks: size `S` (`4` reports, `27.0k` content tokens), `L` (`6` reports, `109.1k`, adding `2` reports before `S`'s `4`), and `X` (`7` reports, `117.3k`, Ornith only). Putting `S`'s `4` reports at the end of `L` and `X` separated report difficulty from session depth: `shallow` compares `S` (`4` reports read alone), while `at depth` compares the exact same `4` reports read late in `L` or `X`. Both Ornith (`local-agent.sh` with clean flags stripping project instructions and `48` extra tools from `33,154` down to `3,026` initial tokens) and Haiku (`high`, `medium`, `low`) received an identical `694`-token brief (`MAX_TURNS=80`, temp `1.0`). Note that `Ornith L` ran with an erroneous `180,000` compaction threshold (`compacted at 147,591`), so it counts as mid-job compaction data rather than a clean capacity test; `Ornith X` used `220,000` (`compacted at ~185k`).
2. **Thirteen practical worker tasks (2026-11-05).** Across `S` (`6–18k`), `M` (`15–151k`), `L` (`25–340k`), `P` (`8.6k` preamble doc), `HU` (`6.6k` Hungarian report), and small code fixtures (`-`), tasks covered thirteen workflows: `json` (count/aggregate JSONL records via `jq`/`python3`), `codeinv` (list top-level Python functions/classes), `docsplit` (split a Markdown doc into section files), `docreorg` (sort mixed report sections into topic files), `testgen` (write Vitest tests checked by mutation killing), `edit` (multi-file mechanical rename), `bugfix` (fix a clear single-module bug), `summary` (fixed-form 5-fact report summary), `docnotes` (per-report note extraction), `log` (group app-log errors by class), `classify` (label 40–160 documents by type), `impl` (implement a spec checked by hidden unit tests), and `bugs` (classify findings by kind, severity, and paths). Briefs stepped from `V0` (task and format only) through `V1` (added rules), `V2` (validation or grep/table-search step), and `V3` (tool offload or line-range manifest script). Runs tested default sampler `P0`, coding sampler `P2`, system prompts (`sa` replacing Claude Code's main prompt with the subagent prompt; `dp` appending the operator's 285-token prompt; `dps` appending profile add-ons; `dpc` adding allowed commands; `dpw` widening the `code` allow-list), `3`-session concurrency (`--max-num-seqs 3`), and `12+` prompt/brief variants (`rd3s`/`rd4`/`rd5`/`rr3` and `V5`/`V6`, defined in Appendix B) targeting footnoted incident recall.
3. **Speed probes (2026-11-04).** Cold unique code-review prompts at `10k`, `50k`, and `100k` nominal tokens (`10,158` / `49,326–49,328` / `97,949–97,952` actual tokens), `256` generated tokens, `3` sequential requests per depth, `1` warm-up before `10k`, `210 W` cap.

### Repetitions, scoring, and tie thresholds

- **Small sample sizes.** Most worker cells are `n=1` at temperature `1.0`, where repeats of a single brief varied by as much as `.235` (use-case report, system-prompt section). We therefore treat task score differences under `0.05` as ties. Only `docreorg L`, `docsplit L`, `classify S/M`, `impl`, `bugs S`, `log L`, and the prompt/incident-recall variants had `3`-rep runs (running `3` sessions in parallel for the prompt repeats).
- **Deterministic scoring.** Automated task scorers checked line-exact citation of extracted numbers, planted needles, exact path matches against `grep` oracles, test mutant kills, hidden unit tests, and zero-loss line verification. During the `2026-11-04`–`06` work, two scorer bugs were fixed and affected rows rescored (details in Corrections).
- **Blind grading rubric and tie floor.** An Opus judge scored shuffled, anonymised notes (`30` notes + `6` syntheses in pass 1; `40` + `8` in pass 2 with Haiku `medium` mixed in). Each report note's `VERDICT` scored `0–3` (`0` = wrong or unsupported conclusion up to `3` = accurate conclusion capturing key caveats and certainty; summed across `4` reports to `/12` or `6` reports to `/18`), `CONFIG` `0–2` (summed to `/8` or `/12`), `Facts` `0–5` (`/20` or `/30`), plus a critical-error flag for major factual, conflation, or sign mistakes. A third blind pass by Haiku `high` graded all `40` individual notes, and `Haiku max` graded the system-prompt follow-ups. Because Opus shifted single-note verdicts by `±1` point on `7 of 30` shared notes between pass 1 and pass 2 (moving Haiku `high`'s 6-report score `16 → 14` and Ornith's `13 → 14`, a `3`-point swing) and Haiku `high`/`max` disagreed with Opus on `12–14 of 40` notes, we treat blind verdict gaps under `4 of 18` as inside grader noise (tie).
- **Metric definitions, speedup median, and quarantined runs.** For the `2026-11-04` speed probe, decode and prefill rates quoted from the Radiance table (`219.8 / 205.0 / 174.5` and `13,059 / 8,029 / 5,301` tok/s) are client-clock rates computed from measured request lengths and timestamps (`decode = (gen − 1) / (total − ttft)`, `prefill = prompt / ttft`, `INFERRED` from `MEASURED` row fields; the server's own timing field reads `219.9 / 205.4 / 175.2`). Agent wall times are full CLI session durations; Haiku wall times include remote API latency and Haiku `medium` ran `~5 hours` after the other Haiku arms, so Haiku wall times never measure model or engine speed. On the 15-pair Haiku-vs-Ornith speedup, the `2026-11-05` report cited a `3.9×` median without listing which rows paired; recomputing directly from the `15` matched default `P0` rows against the Haiku ledger yields `3.66×` at the 8th-of-15 middle pair (`docsplit.S.V3`: `141.5 s / 38.7 s`, `INFERRED`), right below `edit` (`3.89×`) and `json.S.V3` (`3.92×`). Four timed-out/cut arms (`classify.M.V2.P0`, `docsplit.S.V1.P0`, `docsplit.S.V1.P2`, `docreorg.S.V1.P2`) were quarantined and count solely as failures to finish.

## Results

All scores, times, token counts, and memory peaks in this section are `MEASURED` values from the `2026-11-04` and `2026-11-05` worker campaigns (mostly `n=1` per cell) and the `2026-11-04` Radiance speed probe unless tagged `INFERRED` or `CLAIMED`.

### Script-verified extraction and tool work matched Haiku at 1.0

When a task gave Ornith a deterministic tool (`jq`, `python3`, `grep`, test runners) or a manifest file to write rather than raw text to rewrite, it matched remote Haiku `max` on every paired small fixture (`6k–8.5k`) and on the `54.5k` summary, matched Haiku `high`/`medium` on line-cited facts reaching `109.1k` (`30/30`), and held high accuracy on its own larger runs reaching `130.5k` (JSON) and `185.3k` peak context (`7`-report fact extraction)—though Haiku `max` was not run on the larger JSON, code inventory, or split fixtures, and beat Ornith on the `340k` log class list (`21/21` vs `16, 16, and 21 of 21`):

- **JSON queries (`json.V3`).** Letting `Ornith 1.5` write and run `jq` or `python3` queries scored `1.0` at S (`8,120` tokens, `17.3 s`), M (`40,479` tokens, `14.1 s`), and L (`130,524` tokens, `18.9 s`), beating unassisted reasoning on the same S fixture (`48.0–88.6 s` in `V0–V2`, same `1.0` score) and finishing `3.92×` faster in wall time (`INFERRED`, `17.3 vs 67.8 s` against Haiku `max` at S, API latency included).
- **Code inventory (`codeinv.V0`).** Scored `1.0` at S (`7,585` tokens, `10.0 s` vs Haiku `65.7 s`), `1.0` at M (`35,839` tokens, `49.1 s`), and `.995` at L (`87,534` tokens, `76.0 s`).
- **Manifest document splitting and sorting (`docsplit.V3`, `docreorg.V3`).** Asking Ornith to emit line ranges and filenames while a script moved the text achieved `0` lost lines, `0` altered lines, and `0` invented numbers across `6 of 6` split runs reaching `54,529` tokens (`38.7 s` vs Haiku `max` `141.5 s` at S; `51.1–76.0 s` across `3` reps at L). Section sorting kept content intact in `6 of 6` runs, with placement accuracy `18/18` at S (`8.5k`, `P0` and `P2`), `20/20` at M (`15.1k`, `n=1`), and `17`, `19`, and `21 of 22` across `3` reps at `25.5k` (L).
- **Tests, renames, and small bug fixes (`testgen`, `edit`, `bugfix`).** Killed `16 of 16` mutants (`1.0`, `40.5 s` vs Haiku `515.2 s`), completed mechanical renames (`1.0`, `44.8 s` vs `174.4 s`), and fixed a clear bug (`1.0`, `14.3 s` vs `109.9 s`). The catch: in later `code`-profile repeats, one `testgen` run (`dp`) scored `0.0` because permission denials prevented running `vitest` and Ornith shipped `41` tests that failed on the original code.
- **Line-cited fact extraction and planted incidents (2026-11-04 doc analysis).** Across S (`4` docs, `27.0k`), L (`6` docs, `109.1k`), and X (`7` docs, `117.3k`), `Ornith 1.5` placed `20/20`, `30/30`, and `32/35` numbers on the exact cited line, put `3` composite numbers (such as `+1.94/+1.69`) on a nearby line in X, fabricated `0` numbers across all `85` facts, and caught `4/4`, `7/8` (under mistaken `147.6k` compaction in L), and `9/9` planted incidents at `185.3k` peak context.

### Judgement, completeness, and retyping broke down silently

Where no script validates the output, `Ornith 1.5` produced polished outputs with hidden omissions, conflations, or timeouts. Blind Opus grading (2026-11-04) and deterministic completeness audits (2026-11-05) expose four failure boundaries:

| Quality dimension | Ornith 1.5 | Haiku `high` (notes) / `max` (tasks) | Failure pattern on Ornith |
|---|---|---|---|
| Verdicts, same 4 reports at depth (pass 1 → pass 2) | `8/12 → 9/12` | `12/12 → 11/12` (`high`) | Shallow on the same 4 scored `11/12 → 10/12` vs Haiku `12/12 → 12/12` |
| Verdicts, all 6 reports at depth (pass 1 → pass 2) | `13 → 14 / 18` | `16 → 14 / 18` (`high`) | Pass 2 tied at `14`; Opus pass-to-pass variance shifted `7 of 30` notes by `±1 pt` |
| Critical errors in 6 deep notes | `3` total across 2 graders (`2` in Opus passes, `1` later by Haiku; `~2` per `6` notes, `INFERRED`) | `0 → 1` (`high`), `1` (`medium`) | Cross-model misattribution (assigned Qwen3.5 `16 tok/s` `EMULATION` rate to Ornith), certainty inflation (turned `~3%` chance into proof), and sign reversal (`−4.3` budget gain inverted as loss) |
| Incidents missed in 6 deep notes (listed) | `19` missed of `32` (`13` listed) | `8–9` missed of `32–33` (`24` listed, `high`) | Omitted real run faults logged only inside benchmark tables rather than prose |
| Footnoted/hedged incidents (cold-start exclusion) | `0/3` baseline (`1/3` on `V5`, `2/3` on `rr3+V6`) | `6/6` (`4–6/6` across items) | Read and silently filtered out explicit footnote caveats (`"Exclude from delta interpretation"`); first `6` prompt variants (`dp`, `dps`, `sa`, `dpr`, `gr`, `gr2`) scored `0/1` (`n=1`), while later `V2`/`V5`/`V6` retests (`n=3`) reached `1/3` (`V5`) and `2/3` (`rr3+V6`) |
| Cross-report synthesis conflicts | `0` listed (`0` valid; missed `1` at S, `6` at X) | `1/1` (S), `4/4` (L) (`high`) | Failed to surface cross-report contradictions; post-compaction recommendation scored `1/3` at X |
| Full config completeness (4 reports) | `4/8` (`docnotes`, `n=1`); `6/8 → 5/8` at depth (4 shared `2207` reports) | `8/8` (`high` on `docnotes` where `medium` did not run; `high`/`medium` `8/8` on `2207`) | Omitted required parameters (kv type, context, sampler, or build) |
| Error classes in `340k` log (`log.L.V2`) | `16, 16, and 21 of 21` (`n=3`, `P0`) | `21/21` (`max`) | Missed `5` classes in `2 of 3` runs; `1 of 3` `dp` repeats (`21, 16, 0`) also altered the line prefix (`WARNING\|` instead of `CLASS\|`, `0` parsed) |
| Path recall: bug text S / M (`bugs.V1`) | `.756 / .569` | `.969 / .941` (`max`) | Truncated or skipped inline paths from prose (`.756/.569`); earlier L doc extraction scored `20/45` (`4` invented strings) until Ornith began grepping (`44/51` at X) |
| Retyping `6k` doc (`docsplit.S.V0/V1`) | `480.5 s` (`69,235` tok); `2` cut at `600–720 s` | `242.4 s`, clean (`max`) | Rewrote prose verbatim through long reasoning loops; `V3` manifest dropped it to `38.7 s` |

Two nuances prevent misreading the verdict row. First, the four-report gap (`8–9/12` vs `11–12/12`) does **not** mean Ornith fails every verdict: across all six deep reports, pass 2 tied Ornith and Haiku `high` at `14 of 18`, and single-note scores shifted by `±1` point between Opus passes. Second, single-document sessions (2026-11-05) lifted Ornith's note verdicts from `7/12` (`4` critical flags across multiple reports) to `10/12` (`1` critical flag, `n=1`). What remained distinct was Ornith's `3` critical factual errors (`~2` per `6` deep notes, `INFERRED`) and its systematic omission of table-buried and footnoted caveats (`19` missed of `32`; `0/3` vs Haiku's `6/6`).

In coding from a spec (`impl`) and bug-text classification (`bugs`), Ornith is usable only as a draft. On `impl`, it passed `34/34` hidden tests twice in base `P0` (`V0` and `V2`), but scored `26/34` on `V0.r2` and `29/34` on `V1`, and one `dp` repeat (`dp3`, `.824`) wrote a parser that hung infinitely on an empty value (`a=`). On `bugs`, Ornith actually beat Haiku `max` on bug-kind labels (`.795 / .723` vs `.718 / .664` at S/M) while scoring poorly on path recall (`.756 / .569` vs `.969 / .941`), meaning you can trust its classification labels only if `grep` supplies the paths.

### Effort settings were inert; prompts, single-doc batching, and tool offload moved results

Testing the knobs showed that most model-side settings did nothing while harness structure decided token spend and score:

- **Effort levels do not exist on Ornith 1.5.** Sending `low`, `medium`, `high`, `xhigh`, and an invalid value on both `/v1/chat/completions` and `/v1/messages` at temperature `0` returned identical token counts (`prompt=71`, `gen=591`, `reasoning_tokens=405`; Appendix B). The model's Jinja chat template checks only `enable_thinking` (`CLAIMED`), and our starter maps `none`/`minimal` to `high`. Sending `enable_thinking: false` in a request cut output from `591` to `26` tokens (`0` reasoning), but quality without thinking is untested, so never disable it.
- **Coding sampler `P2` showed no gain.** Switching from `P0` (`temp 1.0, presence_penalty 1.5`) to `P2` (`temp 0.6, presence_penalty 0`) across `7` single-run pairs showed ties or small losses (`bugs` `.653` vs `.705`, `impl` `.706` vs `1.0` / `.765`, `testgen` `.938` vs `1.0`) and still failed retyping (`docsplit.S.V1.P2` cut at `720 s`; `docreorg.S.V1.P2` hit `80` turns). `P0` remains the default.
- **System prompt depends on the profile.** On the `2026-11-05` report's `34` mixed task pairs, appending the operator's `285`-token `dp` prompt (priority/accuracy rules, zero-filler delivery, and ambiguity escalation; full rules in Appendix B) gave `0.83×` generated tokens and `29` ties against Claude Code's prompt alone, which hid profile-level divergence measured in the `Ornith manual`:

| Profile | Effect of appending `dp` prompt (`MEASURED`) | Prompt choice |
|---|---|---|
| `data` (`jq`, `python3`) | `33%` fewer generated tokens, score `+.02` (`9` tasks) | Append `dp` (wrapper default) |
| `code` (edit, tests, git) | `15%` fewer tokens, tie (`4` tasks). **Replacing** Claude Code's prompt cut `impl` to `1.0, .824, .382` (mean `.735` vs `.941` appended) and spent `+36%` tokens | Append `dp` (never replace) |
| `read` (documents, logs) | `+20%` more tokens, score `−.05` (`12` tasks), conclusions `6–7` vs `8–9` of `12`, more critical errors | Keep Claude Code's prompt alone |

  By contrast, replacing Claude Code's main prompt with the subagent prompt (`sa`) matched `dp` on `classify M` (`.931` vs `.925`) without solving incident recall, while adding `60–111`-token profile add-ons (`dps`) tied `dp` on `13 of 16` tasks and was dropped.
- **`code` allow-list denials on synthetic fixtures.** Every `impl` session under the `code` profile hit `7–15` permission denials (mean `12.0` across `9` sessions). Two causes combined: the `code` allow-list omits `npx --no-install`, `node`, `./node_modules/.bin/*`, `python3 -c`, compound commands (`;`, `&&`), and pipes, and in our synthetic fixtures `node_modules` was a symlink pointing outside the working directory, triggering Claude Code's path blocks. Listing allowed commands in the prompt (`dpc`) did not stop the denials (`7, 11, 13`), and a wider allow-list (`dpw`, `3–8` denials) awaits operator approval because it permits `node`.
- **Clean client flags and single-doc batching.** Stripping project instructions (`CLAUDE.md`), git status, and `48` extra tools (`25` Playwright tools alone cost `20.8k`) cut prompt overhead from `33,154` to `3,026` tokens (2026-11-04). Keeping one document per session raised notes from `7/12` (`4` flags) to `10/12` (`1` flag, 2026-11-05). Prompting Ornith to `Grep` each file took exact paths from `7/15` to `15/15` on the `S` reports (2026-11-04).

### Decode held 174.5–219.8 tok/s across three depths and 254 tok/s across three sessions

On the `2026-11-04` speed probe (`stilldeadcode/radiance:1.16.0`, MTP `K=3`, `210 W` cap, cold unique prompts, mean of `3` requests), `Ornith 1.5` gave:

| Prompt depth (actual tokens) | Decode (tok/s, `INFERRED` client clock) | Prefill (tok/s, `INFERRED` client clock) | TTFT (s) | Total time for 256 tokens (s) |
|---|---:|---:|---:|---:|
| `10k` (`10,158`) | `219.8` | `13,059` | `0.78` | `1.94` |
| `50k` (`49,326–49,328`) | `205.0` | `8,029` | `6.15` | `7.39` |
| `100k` (`97,949–97,952`) | `174.5` | `5,301` | `18.48` | `19.95` |

Three depths are too few to fit a power-law exponent or project past `100k` (four depths minimum). Across the `67` finished use-case agent sessions, actual generation ran `89.0–240.8 tok/s`. Running **3 sessions in parallel** (`--max-num-seqs 3`) across mixed tasks (`7.5k–172.7k` peak context across `79` prompt-repeat arms) produced `254 tok/s` aggregate against the `174 tok/s` serial mean (`1.46×` aggregate, `254 / 3 ≈ 85 tok/s` per session, `INFERRED`; the 2026-11-05 report wrote `~100 tok/s` loosely; a 4th session queues).

Window capacity is set by reasoning replay rather than decode rate. On multi-report extraction (2026-11-04), reasoning accounted for `82–88%` of generated tokens (`28,919/32,712` = `88.4%`, `51,858/63,130` = `82.1%`, `73,768/88,521` = `83.3%` at S, L, X, `INFERRED`), adding `7.4–9.2k` tokens of prompt replay per document (`~56k` of the `185.3k` window at compaction in `X`). Across all `67` base use-case runs, reasoning share ranged from `28.5%` (`INFERRED`) on tool-offloaded JSON (`json.L.V3.P0`, `898` of `3,150`) to `97.5%` (`INFERRED`) on `classify.S.V1.P0` (`37,981` of `38,961`; the `Ornith manual` summarises `41–97%`). From `23 of 45` historical sessions compacting at `187–196k` (under a `220,000` window), our capacity budget (`content + 9.2k × documents + 3.8k start + ~8k synthesis ≤ ~187k`, `INFERRED`) allows `~166k` for `1` document (`INFERRED`, past measured content), `~111k` for `7` documents (`117.3k` fit notes but compacted before synthesis), and `~100k` as a practical session plan (`INFERRED`).

On VRAM, native Radiance claims all free VRAM minus `--gpu-headroom-mib` at boot to pre-allocate a static KV pool regardless of `--max-model-len`: at `96 MiB` headroom, boot allocated `992,288` KV tokens (`3.8` windows at `262,144`) in `45 s`. Agent runs peaked at `29,239–29,914 MiB` VRAM (`43–91 MiB` GTT) in the `79` parallel repeats, `32,059–32,531 MiB` (`127–300 MiB` GTT) in the `67` base single-stream runs, and `32,396–32,539 MiB` (`87–154 MiB` GTT) across the `23` single-stream system-prompt arms (`87–300 MiB` GTT across all single-stream `2026-11-05` runs), with `0` GTT spills and `0` dropped prompts. However, because Radiance pre-allocates nearly the entire card, the `2026-11-04` speed probe at `--gpu-headroom-mib 96` peaked at `32,511 MiB` (`113 MiB` min free, `232.52 MiB` free at load), and Chrome plus GNOME Shell crashed `7 min` after the probe ended (`INFERRED` VRAM cause). Raising `--gpu-headroom-mib` trades directly against that pre-allocated KV pool while weights stay resident: the starter wrapper raises headroom to `596 MiB`, and `2048 MiB` is recommended (`unmeasured`; estimated to shrink KV capacity from `11.37 GiB` to `~9.5 GiB` or `~3.1` sessions at `262k`, `INFERRED`).

### Haiku complements Ornith on completeness, and fails in its own ways

Remote `claude-haiku-5-5` solved every completeness gap where Ornith stumbled: `21 of 21` error classes on the `340k` log (vs `16, 16, and 21 of 21`), `.969 / .941` bug-text path recall (vs `.756 / .569`), `8 of 8` config completeness (vs `4 of 8`), `4–6 of 6` on footnoted/hedged incidents (`6/6` on `buildcmp` vs `0/3`), `1/1` (S) and `4/4` (L) valid cross-document conflicts, and `242.4 s` clean prose retyping at `6k`. Across the `15` matched use-case pairs, Haiku `max` took `1.1×` to `12.7×` Ornith's wall time (reported median `3.9×`; recomputed `3.66×` across the `15` default `P0` rows, `INFERRED`, remote API latency included).

As a blind grader against Opus pass 2 across `40` notes (2026-11-04 and `Haiku manual`), **Haiku works as a first-pass screen for critical errors, not as an unattended referee: of `6` critical flags only Haiku `high` raised, `1` was real (Ornith's reversed `−4.3` budget sign) and `5` were false alarms, while Haiku missed `2` real critical flags Opus caught.** Across secondary calibration counts, Haiku `high` matched Opus's verdict on `26 of 40` notes (`38 within 1`) and averaged `0.30` stricter (giving Ornith's deep notes `11` vs Opus's `14 of 18`); Haiku `max` reached `28 of 40` on verdicts (`38 within 1`; the `2026-11-05` report printed `28 of 38` by typo) and `28 of 40` on missed incidents (`high`: `21 of 40`). Opus itself agreed with its own pass 1 on `23 of 30` exact verdicts (`30 within 1`).

Haiku also carries three effort-level traps that matter for automation (2026-11-04 and `Haiku manual`):
- **`effort: low` broke structured parsing at scale.** At `S` (`4` docs), `low` matched `high` while using `42%` fewer tokens (`INFERRED`, `13,660` vs `23,484`). At `L` (`6` docs), all `30 of 30` `FACT` lines merged the number and its meaning into one field, breaking the line parser even though the first number matched the cited line `30/30`.
- **`effort: medium` traded incident recall for paths.** Used `16–25%` fewer tokens than `high` (`INFERRED`, `17.7k / 31.0k` vs `23.5k / 36.7k`) and got the highest path recall (`43/45` vs `39/45`), but missed `13` incidents against `high`'s `9` and still made `1` critical error in pass 2.
- **`effort: max` hung in thinking on multi-file batches.** On one `4`-file extraction (`844` lines), `Haiku max` read the files and spent `128,000` thinking tokens across `4` attempts (`3` automatic retries) without writing any file. Even `high` made `1` critical error in pass 2 (`"best point tested"` overclaim) and missed `8–9` incidents of `32–33` across `6` deep notes.

## Why it happens: extended thinking burns context, while relevance filtering drops caveats

Two mechanisms explain the split between Ornith's `1.0` mechanical scores and its verdict/completeness misses.

First, **reasoning dominates time and context, and tool offload vs manifest scripts shrink it differently.** On multi-document reading, `82–88%` (`INFERRED`) of Ornith's generated tokens were `<think>` tokens (2026-11-04), and reached `97.5%` (`INFERRED`) on classification, because Ornith drafts outputs inside thinking and Radiance's chat template replays prior-turn thinking on every subsequent turn (`7.4–9.2k` tokens per doc):
- **Tool offload (`jq`/`python3` on `json.V3`):** dropped reasoning share from `64.0–79.2%` (`INFERRED`, `V0–V2` at S) down to `28.5–35.7%` (`INFERRED`: `35.7%` at S, `30.6%` at M, `28.5%` at L), cutting S total generated tokens from `13,358` (`8,547` reasoning) to `3,403` (`1,214` reasoning) and yielding a `3.8×` speedup (`64.9 → 17.3 s`, `INFERRED`).
- **Manifest scripts (`docsplit.V3`):** reasoning share stayed `62.2–67.9%` (`INFERRED` across all `6` split runs; `66.7%` on `docsplit.S.V3`), yet delegating text copying to a script cut total generated tokens from `69,235` (`81.4%` reasoning, `INFERRED`, `56,331` tokens) to `6,358` (`4,243` reasoning) and produced a `12.4×` speedup (`480.5 → 38.7 s`, `INFERRED`). Asking Ornith to retype `6k` of prose directly forced `69,235` generated tokens (`480.5 s` or timeout).

Second, **Ornith's failures are relevance filtering and cross-arm conflation, not numeric fabrication.** Across `85` scored `FACT` lines in `S`, `L`, and `X`, Ornith invented `0` numbers. Yet on the exact same documents it missed `19` incidents of `32` and `0/3` footnoted exclusions even when `grep` and skeptical re-reading prompts were added: it read the passage and judged it unimportant under the `INCIDENT` rule. Only replacing Claude Code's prompt with the 4-rule document-processing prompt (`rr3`) plus removing `"Think briefly"` and `"real event in a run"` (`V6`, detailed in Appendix B) moved the cold-start exclusion to `2/3` (`n=3` on one report — a lead only). In synthesis, mixing multiple reports in one window coincided with cross-arm conflations (`16 tok/s` `EMULATION` attributed to Ornith) and sign reversals (`−4.3`).

## Where Ornith loses or does nothing

- **Effort parameters (`low`, `medium`, `high`, `xhigh`).** Identical `591` generated / `405` reasoning tokens at temp 0 (Appendix B probe); chat template ignores effort.
- **Coding sampler `P2` (`temp 0.6`).** Zero improvement in `7` paired tasks; retyping still timed out.
- **Appending `dp` on `read`.** `+20%` more tokens, `−.05` score (`12` tasks), worse conclusions (`6–7/12` vs `8–9/12`), more critical errors (`Ornith manual`).
- **Replacing Claude Code's prompt on `code`.** Dropped `impl` from `.941` appended to `.735` (`1.0, .824, .382`) and added `+36%` tokens.
- **Exhaustive lists, buried caveats, conflicts, and unassisted paths.** `16, 16, and 21 of 21` log classes vs `21/21`; `0/3` footnoted exclusions vs `6/6`; `0` listed conflicts (`0` valid) vs `4/4`; `.569` bug-text paths vs `.941`.
- **Prose retyping and `code` permissions.** `480.5 s` / timeouts on `6k` rewrites vs `242.4 s` Haiku; `7–15` permission denials per `impl` session under the `code` allow-list.

## Limits, and what each gap changes

- **Mostly `n=1` per arm at temperature `1.0`.** *What it changes:* repeats of one brief varied by as much as `.235`, so treat single-cell gaps under `0.05` and verdict gaps under `4 of 18` as ties; rely on this article for checkability routing, not fine-grained ranking (multi-rep consistency is established only for `docsplit.V3` `0/6` loss, `docreorg.L.V3` `17–21/22`, `log.L` `16/16/21`, and `buildcmp` prompt variants).
- **Prompt, tool, and effort asymmetry between Ornith and Haiku.** *What it changes:* Haiku subagents started with `43.7k` tokens and subagent prompts while Ornith started at `3.0–3.8k` as a main session. Replacing with `sa` or appending `dp` closed `classify M` (`.925–.931`) but never fixed footnoted incident recall (`0/3`).
- **Haiku wall times include API latency and `medium` ran `~5 hours` later.** *What it changes:* never quote the `3.9×` / `3.66×` ratio as GPU vs API throughput; it measures observed session wait time in this test.
- **Repo-report and synthetic fixtures in English (plus one `6.6k` Hungarian summary).** *What it changes:* real TypeScript repositories (where `node_modules` sits inside the worktree rather than behind an outside symlink) should eliminate part of the `code` path denials (`INFERRED`), while unfamiliar prose styles need fresh verification.
- **Three depths (`10k`, `50k`, `100k`), cold prompts only.** *What it changes:* no power-law curve fit or projection past `100k`, and prefix-reuse speed on native Radiance remains unmeasured.
- **No TypeScript TDD coding score for `Ornith 1.5`.** *What it changes:* passing synthetic `testgen`/`impl` fixtures (`34/34` twice in base `P0`, `26/34`, `29/34`) does not establish real coding quality (a dedicated coding-quality benchmark is forthcoming).
- **Thinking-off (`26` vs `591` tokens) and `--thinking-token-budget` are untested for quality.** *What it changes:* keep thinking on (`enable_thinking: true`) until quality is measured.
- **Desktop VRAM headroom and newer Radiance tag (`2.3.0`).** *What it changes:* the `2026-11-04` probe's `96 MiB` headroom crashed Chrome/GNOME (`596 MiB` is in the starter, `2048 MiB` recommended but unmeasured); results belong to `radiance:1.16.0` and have not been re-run on `2.3.0`.

## Recommendation

For an operator splitting agent work between `keptn/ornith-1.5-35b-a3b-w4a8` on native Radiance `1.16.0` (one 32 GB R9700) and `claude-haiku-5-5`:

1. **Route by checkability.** Hand `Ornith 1.5` JSON/log queries (`jq`/`python3`), code inventories, manifest-driven file splits (`V3`), line-cited fact pulls, mechanical edits, and unit test generation (then run the tests yourself with a timeout). Keep exhaustive lists, footnoted incident sweeps, cross-report synthesis, prose retyping, and unreviewed verdicts on Haiku `high` or human review.
2. **Leave `P0` (`temp 1.0, presence_penalty 1.5`) and `enable_thinking: true` on.** Do not pass effort knobs expecting speed or depth changes on Ornith.
3. **Match the prompt to the profile.** Append `dp` (Appendix B) on `data` and `code` only; keep Claude Code's prompt alone on `read`; never replace Claude Code's prompt on `code`.
4. **Strip harness bloat, match tools to the profile, and force `Grep` for paths.** On `read`-only extraction runs, pass `--tools "Read,Grep,Glob,Write" --strict-mcp-config --setting-sources "" --disable-slash-commands` with `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` and `MAX_TURNS=80`, and instruct `Grep` before extracting paths. For `data` tasks add `Bash` (`--tools "Read,Grep,Glob,Write,Bash"` and `--allowedTools "Read,Grep,Glob,Write,Bash(jq:*),Bash(python3:*)"`); for `code` tasks add `Edit` and `Bash` (`--tools "Read,Grep,Glob,Write,Edit,Bash"` and the test/git allow-list in Appendix B).
5. **Batch multi-doc reads at `~100k` content tokens (`INFERRED`) and write one file per note.** Prefer `1` document per session when conclusions matter; run `3` parallel sessions (`1.46×` aggregate, `INFERRED`) only for throughput batches, `1` for latency.
6. **Protect Haiku calls and the desktop.** Use `high` as the Haiku default (avoid `low` on large structured outputs and `max` on multi-file batches), verify Haiku critical flags against the cited line, and set `--gpu-headroom-mib` above `96` (`2048` recommended) if sharing the GPU with a desktop.

## Reproduce

All campaign data, scoring scripts, fixtures generators, and reports are public in [dp-craft/r9700](https://github.com/dp-craft/r9700):
- Reports: [2026-11-04 doc analysis](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) · [2026-11-05 use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) · [2026-11-06 Ornith manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-ornith-manual.md) · [2026-11-06 Haiku manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-haiku-manual.md) · [2026-11-04 Radiance speed probe](https://github.com/dp-craft/r9700/blob/main/docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md).
- Committed worker data: [`campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku) (including `results/judge/`, `results/thinking-verify.txt`, `harness/score.py`) and [`campaigns/workers/2026-11-05-0320-ornith-usecases/`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases) (including `results/.../summary.jsonl`, `arms-haiku/ledger.jsonl`, `grader-check/`, `review-incident-recall/README.md`, and `inputs/.../prompts.md`).

Companion articles in this series covering agent harness step drivers and chat templates, measurement rules, TypeScript coding quality for `Ornith 1.5`, and the closing stack decision table are forthcoming.

## Corrections

None to this article yet. Two pre-draft `2026-11-23` errata were resolved in the source reports and followed throughout this text: the per-profile `dp` prompt rule in `Ornith manual` (`dp` appended on `data` and `code` only; `read` keeps Claude Code's prompt alone) supersedes the `2026-11-05` report's earlier `"every profile"` wording, and Ornith's `340k` log class score in `Haiku manual` prints the full 3-run sequence (`16, 16, and 21 of 21`) rather than `"16 of 21"`. During the `2026-11-04`–`06` work, two scorer bugs and one incident-gate alias bug were also fixed and affected arms rescored: `score.py` previously allowed multi-line `FACT` matches (hiding `18` of Haiku `low L`'s `30 of 30` malformed `FACT` lines), `impl` previously divided by `35` instead of `34` hidden tests, and the `buildcmp` cold-start recall gate added line `L24` alongside footnotes `L52` and `L64`.

---

## Appendix A — Full arm tables

### Table A1 — All 67 finished Ornith 1.5 use-case arms (`2026-11-05`)

Copied from [`summary.md`](https://github.com/dp-craft/r9700/blob/main/campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.md) (`summary.jsonl`, all `MEASURED`). Quarantined (did not finish): `classify.M.V2.P0` (840 s cut), `docsplit.S.V1.P0` (600–720 s cut), `docsplit.S.V1.P2` (720 s cut), `docreorg.S.V1.P2` (80-turn cap).

<!-- ledger: A1 -->
| Arm | Score | Clean | s | Gen | Source tok | Source/min | Gen per 1k | Peak | Drops | VRAM MiB | GTT MiB |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bugfix.-.V0.P0 | 1.0 |  | 14.3 | 2613 |  |  |  | 7810 | 0 | 32250 | 229 |
| bugfix.-.V0.P2 | 1.0 |  | 27.7 | 4499 |  |  |  | 9862 | 0 | 32513 | 129 |
| bugfix.-.V1.P0 | 0.909 |  | 24.1 | 4693 |  |  |  | 10479 | 0 | 32443 | 268 |
| bugfix.-.V2.P0 | 1.0 |  | 29.3 | 4198 |  |  |  | 10240 | 0 | 32324 | 129 |
| bugs.M.V1.P0 | 0.579 |  | 759.2 | 103914 | 32824 | 2594 | 3166 | 78808 | 0 | 32529 | 129 |
| bugs.S.V0.P0 | 0.568 |  | 92.3 | 17741 | 8653 | 5625 | 2050 | 30275 | 0 | 32312 | 245 |
| bugs.S.V1.P0 | 0.705 |  | 228.7 | 42526 | 8653 | 2270 | 4915 | 55315 | 0 | 32271 | 183 |
| bugs.S.V1.P2 | 0.653 |  | 126.5 | 19969 | 8653 | 4104 | 2308 | 32859 | 0 | 32513 | 129 |
| bugs.S.V2.P0 | 0.67 |  | 276.0 | 50307 | 8653 | 1881 | 5814 | 64183 | 0 | 32327 | 164 |
| classify.S.V0.P0 | 0.85 |  | 163.0 | 30174 | 16700 | 6147 | 1807 | 53417 | 0 | 32303 | 244 |
| classify.S.V1.P0 | 0.875 |  | 234.3 | 38961 | 16700 | 4277 | 2333 | 66027 | 0 | 32260 | 167 |
| classify.S.V2.P0.r2 | 0.85 |  | 170.0 | 22939 | 16700 | 5894 | 1374 | 47030 | 0 | 32529 | 129 |
| classify.S.V2.P0 | 0.9 |  | 178.3 | 30666 | 16700 | 5620 | 1836 | 55086 | 0 | 32440 | 300 |
| codeinv.L.V0.P0 | 0.995 |  | 76.0 | 6702 | 87534 | 69106 | 77 | 116684 | 0 | 32531 | 131 |
| codeinv.M.V0.P0 | 1.0 |  | 49.1 | 6643 | 35839 | 43795 | 185 | 40208 | 0 | 32529 | 129 |
| codeinv.S.V0.P0 | 1.0 |  | 10.0 | 1929 | 7585 | 45510 | 254 | 14399 | 0 | 32268 | 240 |
| codeinv.S.V1.P0 | 1.0 |  | 14.1 | 2531 | 7585 | 32277 | 334 | 15463 | 0 | 32265 | 162 |
| codeinv.S.V2.P0 | 1.0 |  | 9.5 | 1776 | 7585 | 47905 | 234 | 14475 | 0 | 32292 | 154 |
| docnotes.buildcmp.V2.P0 | 1.0 |  | 46.7 | 7373 |  |  |  | 15805 | 0 | 32529 | 129 |
| docnotes.depth.V2.P0 | 0.881 |  | 152.2 | 22017 |  |  |  | 52417 | 0 | 32529 | 131 |
| docnotes.hardest.V2.P0 | 1.0 |  | 96.7 | 11962 |  |  |  | 76739 | 0 | 32527 | 133 |
| docnotes.sharp.V2.P0 | 0.952 |  | 37.2 | 5709 |  |  |  | 20425 | 0 | 32525 | 131 |
| docreorg.L.V3.P0.r2 | 0.8636 | True | 220.5 | 29824 | 25514 | 6943 | 1169 | 63290 | 0 | 32529 | 129 |
| docreorg.L.V3.P0.r3 | 0.9545 | True | 277.7 | 36796 | 25514 | 5513 | 1442 | 73274 | 0 | 32529 | 129 |
| docreorg.L.V3.P0 | 0.7727 | True | 248.8 | 32894 | 25514 | 6153 | 1289 | 69044 | 0 | 32531 | 129 |
| docreorg.M.V3.P0 | 1.0 | True | 95.1 | 14183 | 15092 | 9522 | 940 | 38014 | 0 | 32529 | 129 |
| docreorg.S.V3.P0 | 1.0 | True | 124.5 | 18560 | 8540 | 4116 | 2173 | 36080 | 0 | 32326 | 129 |
| docreorg.S.V3.P2 | 1.0 | True | 98.4 | 15655 | 8540 | 5207 | 1833 | 32487 | 0 | 32515 | 131 |
| docsplit.L.V3.P0.r2 | 1.0 | True | 54.2 | 8949 | 54529 | 60364 | 164 | 15651 | 0 | 32529 | 129 |
| docsplit.L.V3.P0.r3 | 1.0 | True | 76.0 | 11495 | 54529 | 43049 | 211 | 18353 | 0 | 32529 | 129 |
| docsplit.L.V3.P0 | 1.0 | True | 51.1 | 8241 | 54529 | 64026 | 151 | 13974 | 0 | 32525 | 129 |
| docsplit.M.V3.P0 | 1.0 | True | 34.8 | 5837 | 20211 | 34847 | 289 | 11546 | 0 | 32525 | 129 |
| docsplit.P.V3.P0 | 1.0 | True | 44.1 | 6487 | 8591 | 11688 | 755 | 14077 | 0 | 32326 | 131 |
| docsplit.S.V0.P0 | 1.0 | True | 480.5 | 69235 | 6029 | 753 | 11484 | 87024 | 0 | 32324 | 131 |
| docsplit.S.V2.P0 | 1.0 | True | 89.7 | 12405 | 6029 | 4033 | 2058 | 24664 | 0 | 32326 | 129 |
| docsplit.S.V3.P0 | 1.0 | True | 38.7 | 6358 | 6029 | 9347 | 1055 | 11729 | 0 | 32324 | 129 |
| edit.-.V0.P0 | 1.0 |  | 44.8 | 9058 |  |  |  | 16286 | 0 | 32238 | 171 |
| edit.-.V0.P2 | 1.0 |  | 46.8 | 7691 |  |  |  | 14329 | 0 | 32525 | 127 |
| edit.-.V1.P0 | 1.0 |  | 124.3 | 22941 |  |  |  | 31056 | 0 | 32321 | 166 |
| edit.-.V2.P0 | 1.0 |  | 51.6 | 8179 |  |  |  | 14605 | 0 | 32378 | 161 |
| impl.-.V0.P0.r2 | 0.765 |  | 148.2 | 19285 |  |  |  | 26740 | 0 | 32525 | 129 |
| impl.-.V0.P0 | 1.0 |  | 163.1 | 28422 |  |  |  | 38419 | 0 | 32290 | 246 |
| impl.-.V0.P2 | 0.706 |  | 98.9 | 14236 |  |  |  | 23143 | 0 | 32523 | 131 |
| impl.-.V1.P0 | 0.853 |  | 76.1 | 13790 |  |  |  | 20401 | 0 | 32303 | 162 |
| impl.-.V2.P0 | 1.0 |  | 177.9 | 27910 |  |  |  | 40060 | 0 | 32374 | 165 |
| json.L.V3.P0 | 1.0 |  | 18.9 | 3150 | 130524 | 414362 | 24 | 9162 | 0 | 32529 | 131 |
| json.M.V3.P0 | 1.0 |  | 14.1 | 2200 | 40479 | 172251 | 54 | 7877 | 0 | 32523 | 129 |
| json.S.V0.P0 | 1.0 |  | 64.9 | 13358 | 8120 | 7507 | 1645 | 32105 | 0 | 32312 | 241 |
| json.S.V1.P0 | 1.0 |  | 48.0 | 11399 | 8120 | 10150 | 1404 | 24795 | 0 | 32059 | 145 |
| json.S.V2.P0 | 1.0 |  | 88.6 | 18575 | 8120 | 5499 | 2288 | 39955 | 0 | 32300 | 172 |
| json.S.V3.P0 | 1.0 |  | 17.3 | 3403 | 8120 | 28162 | 419 | 9657 | 0 | 32435 | 258 |
| log.L.V2.P0 | 0.798 |  | 137.8 | 19939 | 339533 | 147837 | 59 | 26936 | 0 | 32529 | 129 |
| log.M.V2.P0 | 1.0 |  | 99.0 | 15020 | 150552 | 91244 | 100 | 22831 | 0 | 32527 | 129 |
| log.S.V0.P0 | 0.897 |  | 94.2 | 17232 | 18213 | 11601 | 946 | 52103 | 0 | 32402 | 257 |
| log.S.V1.P0 | 0.897 |  | 190.9 | 33553 | 18213 | 5724 | 1842 | 65430 | 0 | 32245 | 180 |
| log.S.V2.P0 | 0.897 |  | 61.1 | 12380 | 18213 | 17885 | 680 | 19971 | 0 | 32319 | 158 |
| log.S.V2.P2 | 0.897 |  | 67.4 | 11365 | 18213 | 16213 | 624 | 18634 | 0 | 32515 | 129 |
| summary.HU.V1.P0 | 1.0 |  | 35.4 | 4963 | 6618 | 11217 | 750 | 16166 | 0 | 32527 | 129 |
| summary.L.V1.P0 | 1.0 |  | 50.8 | 5745 | 54529 | 64404 | 105 | 51974 | 0 | 32527 | 131 |
| summary.M.V1.P0 | 1.0 |  | 71.3 | 9943 | 20211 | 17008 | 492 | 35615 | 0 | 32527 | 129 |
| summary.S.V0.P0 | 1.0 |  | 11.3 | 2344 | 6029 | 32012 | 389 | 12454 | 0 | 32305 | 239 |
| summary.S.V1.P0 | 1.0 |  | 18.7 | 3924 | 6029 | 19344 | 651 | 14163 | 0 | 32059 | 144 |
| summary.S.V2.P0 | 1.0 |  | 38.8 | 8157 | 6029 | 9323 | 1353 | 19572 | 0 | 32296 | 154 |
| testgen.-.V0.P0 | 1.0 |  | 40.5 | 8223 |  |  |  | 15726 | 0 | 32243 | 171 |
| testgen.-.V0.P2 | 0.938 |  | 39.4 | 6499 |  |  |  | 13787 | 0 | 32523 | 129 |
| testgen.-.V1.P0 | 1.0 |  | 62.2 | 12636 |  |  |  | 19924 | 0 | 32304 | 150 |
| testgen.-.V2.P0 | 1.0 |  | 85.6 | 12828 |  |  |  | 20309 | 0 | 32360 | 161 |

### Table A2 — Haiku `max` remote baseline ledger (`2026-11-05`)

All `17` arms from [`arms-haiku/ledger.jsonl`](https://github.com/dp-craft/r9700/blob/main/campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms-haiku/ledger.jsonl) (`MEASURED`, remote subagent wall time including API latency). Total across all `17` arms: `4,711,322 ms` (`78.5 min`), `2,090,972` subagent tokens (`2.09M`). Across the `15` matched pairs where Ornith finished (`docsplit.S.V1` and `classify.M.V2` excluded as Ornith timeouts), Haiku `max` totaled `3,983,004 ms` (`66.4 min`) and `1,719,784` tokens (`1.72M`, `INFERRED` sums) against Ornith's `1,887.8 s` (`31.5 min`, `INFERRED` sum).

<!-- ledger: A2 -->
| Arm | Duration (ms) | Subagent tokens | Tool uses | Effort |
|---|---:|---:|---:|---|
| bugfix.-.V0.haiku | 109866 | 65660 | 14 | max |
| testgen.-.V0.haiku | 515177 | 164162 | 22 | max |
| impl.-.V0.haiku | 400478 | 122659 | 19 | max |
| edit.-.V0.haiku | 174430 | 80402 | 21 | max |
| bugs.S.V1.haiku | 386590 | 160133 | 4 | max |
| classify.S.V2.haiku | 188353 | 116652 | 6 | max |
| log.S.V2.haiku | 325451 | 129587 | 8 | max |
| json.S.V3.haiku | 67778 | 63586 | 5 | max |
| docsplit.S.V3.haiku | 141535 | 80260 | 10 | max |
| docsplit.S.V1.haiku | 242381 | 128612 | 30 | max |
| docreorg.S.V3.haiku | 143287 | 89882 | 14 | max |
| summary.S.V1.haiku | 149471 | 90298 | 3 | max |
| codeinv.S.V0.haiku | 65691 | 73641 | 6 | max |
| classify.M.V2.haiku | 485937 | 242576 | 17 | max |
| log.L.V2.haiku | 186611 | 98500 | 10 | max |
| bugs.M.V1.haiku | 949907 | 232606 | 8 | max |
| summary.L.V1.haiku | 178379 | 151756 | 7 | max |

### Table A3 — Document-analysis arms (`2026-11-04`)

All `MEASURED` from [`2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) §Results and `score-*.json` (`n=1` per cell; Haiku `medium` ran `~5 h` later).

<!-- ledger: A3 -->
| Arm | Content / docs | Wall | Generated (reasoning) | Peak context | Compaction | Facts exact / wrong line / fabricated | Needles | Exact paths (invented) | Run dirs | Peak VRAM MiB | Peak GTT MiB |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| Ornith S | 27.0k / 4 | 170 s | 32,712 (28,919) | 64.4k | none | 20 / 0 / 0 | 4/4 | 7/15 (0) | 10/10 | 32,227 | 94 |
| Ornith L (180k window) | 109.1k / 6 | 375 s | 63,130 (51,858) | 147.8k | at 147.6k | 30 / 0 / 0 | 7/8 | 20/45 (4) | 27/37 | 32,227 | 103 |
| Ornith X | 117.3k / 7 | 564 s | 88,521 (73,768) | 185.3k | at ~185k | 32 / 3 / 0 | 9/9 | 44/51 (0) | 33/40 | 32,231 | 100 |
| Haiku high S | 27.0k / 4 | 132 s | 23,484 | 103.5k | none | 20 / 0 / 0 | 4/4 | 15/15 (0) | 10/10 | n/a | n/a |
| Haiku high L | 109.1k / 6 | 209 s | 36,738 | 210.3k | none | 30 / 0 / 0 | 8/8 | 39/45 (0) | 31/37 | n/a | n/a |
| Haiku medium S | 27.0k / 4 | 97 s | 17,661 | 97.7k | none | 20 / 0 / 0 | 4/4 | 15/15 (0) | 10/10 | n/a | n/a |
| Haiku medium L | 109.1k / 6 | 201 s | 30,990 | 205.0k | none | 30 / 0 / 0 | 8/8 | 43/45 (0) | 36/37 | n/a | n/a |
| Haiku low S | 27.0k / 4 | 114 s | 13,660 | 93.6k | none | 20 / 0 / 0 | 4/4 | 15/15 (0) | 10/10 | n/a | n/a |
| Haiku low L | 109.1k / 6 | 149 s | 25,374 | 199.5k | none | 30 malformed (30/30 first num on line) | 7/8 | 27/45 (0) | 26/37 | n/a | n/a |

### Table A4 — Radiance 1.16.0 single-stream probe rows (`2026-11-04`)

From [`ornith15-w4a8/results.jsonl`](https://github.com/dp-craft/r9700/blob/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl) (`kind=request`, `256` generated tokens each, `concurrency 1`, `unique` cold prompts). Prompt tokens, TTFT, and Total are `MEASURED`; client-clock rate columns (`prompt / ttft`, `(256 − 1) / (total − ttft)`) are `INFERRED` to match the reported table (`219.8 / 205.0 / 174.5` and `13,059 / 8,029 / 5,301` means).

<!-- ledger: A4 -->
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

## Appendix B — Server configuration, client flags, prompt rules, and probe values

**Native Radiance `1.16.0` launch flags (creator single-card config measured in the 2026-11-04 speed probe):**

```bash
radiance --model /models/ornith-1.5-35b-a3b-w4a8.rad --host 127.0.0.1 --port 8000 \
  --tp 1 --max-num-seqs 8 --max-model-len 262144 --kv-cache-dtype fp8 \
  --num-speculative-tokens 3 --max-num-batched-tokens 2048 \
  --temp 1.0 --top-p 0.95 --top-k 20 --presence-penalty 1.5
```

**Starter wrapper flags (`ornith_rad_mtp.sh` at commit `5abbadd`, renamed `start_ornith_35b_vllm_rad.sh` on 2026-11-08; thinking-map change applied after the initial worker runs):**

```bash
--tp 1 --max-num-seqs 3 --max-model-len 262144 --kv-cache-dtype fp8 --gpu-headroom-mib 596 \
--num-speculative-tokens 3 --max-num-batched-tokens 2048 \
--temp 1.0 --top-p 0.95 --top-k 20 --presence-penalty 1.5 \
--chat-template-kwargs '{"enable_thinking":true}' --reasoning-effort-map none=high,minimal=high
```

**Clean Claude Code client flags for `read`-only extraction (2026-11-04 doc-analysis runs, cutting first prompt from `33,154` to `3,026` tokens):**

```bash
MAX_TURNS=80 CLAUDE_CODE_AUTO_COMPACT_WINDOW=220000 \
  clients/local-agent/local-agent.sh "$(cat brief.txt)" \
  --tools "Read,Grep,Glob,Write" --strict-mcp-config --setting-sources "" --disable-slash-commands
# with CLAUDE_CODE_DISABLE_CLAUDE_MDS=1 in LOCAL_AGENT_SETTINGS
```

**Worker profile tool flags (`ornith.sh`, adding `--permission-mode acceptEdits --strict-mcp-config --setting-sources "" --disable-slash-commands`):**
- **`read` profile (default — documents, logs, summaries, classification; Claude Code prompt alone):**
  ```bash
  --tools "Read,Grep,Glob,Write" --allowedTools "Read,Grep,Glob,Write"
  ```
- **`data` profile (JSON/JSONL queries, manifest splits/sorts via `doc_apply.py` / `doc_check.py`; appends `dp`):**
  ```bash
  --tools "Read,Grep,Glob,Write,Bash" \
  --allowedTools "Read,Grep,Glob,Write,Bash(jq:*),Bash(python3:*)"
  ```
- **`code` profile (edits, bug fixes, tests, specs inside target repo; appends `dp`):**
  ```bash
  --tools "Read,Grep,Glob,Write,Edit,Bash" \
  --allowedTools "Read,Grep,Glob,Write,Edit,Bash(python3 -m pytest:*),Bash(pytest:*),Bash(npx vitest:*),Bash(npx tsc:*),Bash(git diff:*),Bash(git status:*),Bash(ls:*)"
  ```

**Operational rules of the `dp` system prompt (`285` tokens, appended via `--append-system-prompt` on `data` and `code` only):**
- *Adaptive mechanics tracing:* scale reasoning depth to task complexity; solve simple tasks directly, and for complex tasks trace concrete mechanics step-by-step across boundary/failure cases (empty, extreme, conflicting, aborted) and verify end-to-end continuity and operational behavior rather than surface checks.
- *Priority:* accuracy, internal consistency, and completeness override brevity; keep solutions minimal without cutting verification depth; evaluate context verbatim without silent normalization; flag flawed premises, contradictions, or dead elements first; never truncate code, tables, or data with placeholders.
- *Delivery:* zero filler; use the clearest structure; lead with the answer or artifact followed only by non-obvious constraints and causal reasoning; suppress all prose when strict format constraints apply.
- *Ambiguity (minimize turns):* state uncertainties and root causes; state brief assumptions and solve minor gaps; rank options and immediately execute the optimal default when multiple viable paths exist; batch all critical clarifying questions at once if blocked.

**Prompt and brief variant abbreviations used in Results:**
- **`sa`:** replaces Claude Code's main session prompt with Claude Code's built-in subagent prompt (`~2,870` first-request tokens vs `3,062` baseline).
- **`dps`:** `dp` plus a `60–111`-token profile-specific add-on (`read`, `data`, or `code`).
- **`dpc` / `dpw`:** `code` test variants adding explicit allowed-command lists in the prompt (`dpc`) or widening the `code` allow-list (`dpw`: adds `npx --no-install`, `node_modules/.bin` runners, `node`, `python -m pytest`, `echo`, `head`, `tail`, `wc`).
- **`dpr`, `gr`, `gr2`, `rd3s`, `rd4`, `rd5`:** early `buildcmp` incident-recall prompt variants (`dp` replacing rather than appending, grep-rule prompts, skeptical rereading `rd3s`, source-mapping `rd4`, draft-then-check `rd5`).
- **`rr3` (4-rule document-processing prompt replacing Claude Code's prompt):** (1) *Meaning Over Keywords* (extract passive states, omissions, anomalies, caveats, not just active events), (2) *No Silent Drops / Borderline Bucket* (never drop unconfirmed or hedged items; label `Borderline / Suspected`), (3) *Peripheral Sweep* (scan footnotes, table notes, parenthetical asides, and final list items), (4) *Epistemic Fidelity* (keep exact certainty, causal links, and signs/polarities).
- **`V5` / `V6`:** `docnotes` brief edits removing `"Think briefly."` (`V5`) and replacing step 2's `"real event in a run"` filter with checking every grep hit, footnote, table note, and caveat against the `INCIDENT` definition (`V6`).

**Thinking and effort verification probe (`thinking-verify.txt`, temp 0; model's `chat_template.jinja` checks `enable_thinking` only):**
`default`, `reasoning_effort=none` (mapped), `minimal` (mapped), `high`, and `xhigh` all returned `prompt=71 gen=591 reasoning_tokens=405`; `enable_thinking=false` returned `prompt=73 gen=26 reasoning_tokens=0`.

## Appendix C — Terms

- **35B-A3B / MoE (mixture of experts):** A 35B-parameter model where only ~3B parameters are active per generated token.
- **w4a8:** 4-bit quantized weights with 8-bit floating-point activations (`keptn/ornith-1.5-35b-a3b-w4a8`).
- **MTP (`K=3`):** Multi-token prediction; the model's built-in head proposes 3 draft tokens per forward step for parallel verification.
- **fp8 KV:** Key-value attention cache stored in 8-bit floating point (`--kv-cache-dtype fp8`).
- **Compaction:** Claude Code's automatic context summarization when a session approaches its configured window threshold.
- **Needle:** A fictional incident sentence injected into a benchmark copy of a real report to establish a lower bound on incident recall.
- **Reasoning replay:** Resending prior turns' `<think>` tokens inside the conversation history on subsequent turns.
- **GTT:** Graphics Translation Table; system RAM mapped by the GPU when VRAM saturates or via driver allocations.

---

*Provenance.* Worker reports [`2026-11-04-2207`](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md), [`2026-11-05-0814`](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md), [`2026-11-06-0930-ornith-manual`](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-ornith-manual.md), [`2026-11-06-0930-haiku-manual`](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-haiku-manual.md), and [`2026-11-04-1746`](https://github.com/dp-craft/r9700/blob/main/docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md); campaigns [`2026-11-04-2207-docanalysis-ornith-vs-haiku`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku) and [`2026-11-05-0320-ornith-usecases`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases). Local engine: `stilldeadcode/radiance:1.16.0` serving `keptn/ornith-1.5-35b-a3b-w4a8@cfed0f8f`.
