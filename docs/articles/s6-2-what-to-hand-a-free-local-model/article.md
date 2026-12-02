<!-- article
id: S6.2
version: 1
updated: 2026-12-02
published: none
skeleton: docs/analysis/series-s6-local-in-practice.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# What to hand a free local 35B-A3B worker: script-checkable jobs to Ornith 1.5 on one AMD R9700, complete lists and final verdicts to Haiku

**Across 67 finished use-case sessions and three multi-report runs covering up to seven reports (mostly n=1 per arm), Ornith 1.5 35B-A3B on native Radiance 1.16.0 matched a cloud subagent wherever a script, test suite, or `grep` verifies output, with zero API spend. For exhaustive lists, footnoted caveats, prose paths, retyping, and unreviewed verdicts, it missed items or reversed signs and still requires Haiku or human review.**

Dajka Péter (dp-craft) · updated 2026-12-02 · measurements taken 2026-11-04 to 2026-11-06

**Stack as of the measurements.** AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB class; 32,624 MiB reported), 210 W board cap (`MEASURED`, hwmon `power1_cap` 2026-11-04; not logged 2026-11-05), PCIe 8 GT/s x16, governor `powersave`, 31 GB RAM, 4.7 GiB swap · Ubuntu 24.04, kernel `7.0.0-38-generic` · `stilldeadcode/radiance:1.16.0` @ `sha256:b1017ce0e615…` (native `.rad`, not vLLM) serving `keptn/ornith-1.5-35b-a3b-w4a8` @ `cfed0f8f` (`W4A8` 35B MoE, ~3B active; distinct from July `Ornith-1.0-35B` GGUF) · `--max-model-len 262144`, `fp8` KV, `MTP K=3` (50.0% accepted), `--max-num-batched-tokens 2048`, sampler `P0` (`temp 1.0`, `top_p 0.95`, `top_k 20`, `presence_penalty 1.5`, `min_p 0.00`), `enable_thinking: true`, `--max-num-seqs 3` repeats / `8` (`--gpu-headroom-mib 96`) probe · Claude Code `2.1.312` headless via `local-agent.sh` (`MAX_TURNS=80`, compact `180,000` on `L` by mistake vs `220,000` on `X`) and `ornith.sh` (`read`, `data`, `code`) · remote `claude-haiku-5-5` subagents at effort `high`, `medium`, `low` (2026-11-04) and `max` (2026-11-05). Radiance `1.16.0` was superseded 2026-11-27 (`2.3.0`, untested here). Commands in Appendix B.

> **How this was written.** Hardware: self-purchased AMD Radeon AI PRO R9700; no affiliation with or material connection to AMD, Anthropic, Radiance, or model publishers. Harnesses, analysis, and articles are independent work by the author. Drafting: an LLM agent (Claude) drafted this article from the author's committed reports and data; measurements, analysis decisions, and conclusions are the author's, edited and approved by Dajka Péter (dp-craft). Data: public at [dp-craft/r9700](https://github.com/dp-craft/r9700) ([doc-analysis](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku) and [use-case](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases) campaigns).

## Summary

Across seven reports (117.3k content tokens, mostly n=1 per arm), Ornith 1.5 35B-A3B on native Radiance 1.16.0 put 32 of 35 extracted numbers on the exact cited line, fabricated 0, and caught 9 of 9 planted incidents at 185.3k peak context. Across 67 use-case runs, it held cloud reliability on script-checked work (JSON 1.0 to 130,524 tokens, Python inventory 1.0 to 35,839 and .995 at 87,534, 0 lost split lines in 6 of 6 to 54,529, 16 of 16 mutants killed) at zero API cost, finishing 15 paired tasks 1.1× to 12.7× faster than Haiku `max` (3.66× median, `INFERRED`, API latency included). On open judgement, Opus scored Ornith 8/12 and 9/12 on four deep reports vs Haiku `high`'s 12/12 and 11/12; pass 2 tied all six at 14 of 18, yet Ornith missed 19 incidents of 32 (vs 8–9) and made 3 critical errors across 6 deep notes. Route script-checkable jobs locally; keep lists, footnotes, prose paths, retyping, and unreviewed verdicts on Haiku `high` or human review.

## Key table: where a free local 35B-A3B worker is good enough, and where it is not

All cells are `MEASURED` unless tagged; most arms are `n=1`. Treat score gaps under `0.05` and blind verdict gaps under `4 of 18` as ties.

- **Sizes:** `S` (`6k–27k`; `4` docs), `M` (`15k–151k`), `L` (`25k–340k`; `6` docs), `X` (`117.3k`; `7` docs), `P` (`8.6k` preamble), `HU` (`6.6k` Hungarian), `-` (code fixture).
- **Briefs:** `V0` (task/format), `V1` (rules), `V2` (validation/`grep`), `V3` (`jq`/`python3` or manifest script).
- **Samplers & profiles:** `P0` (`temp 1.0`, `presence_penalty 1.5`), `P2` (`temp 0.6`, `0`), `dp` (285-token prompt appended on `data`/`code` only; `read` keeps Claude Code's prompt).
- **Depth & rubric:** `shallow` (`S` alone) vs `at depth` (same `4` at end of `L` or `X`). Blind Opus `VERDICT` `0–3`/report (`/12` or `/18`).

| Job | Verdict | Evidence (with n) | Source |
|---|---|---|---|
| JSON / JSONL queries via `jq` or `python3` (to 131k) | ✓ Use | `1.0` S (`8.1k`), M (`40.5k`), L (`130.5k`); `17.3 s` vs Haiku `max` `67.8 s` S (`n=1`/size; `48.0–88.6 s` unassisted S) | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md); `json.*.V3.P0` |
| Python code inventory (to 88k) | ✓ Use | `1.0` S (`7.6k`), M (`35.8k`), `.995` L (`87.5k`); `10.0 s` vs Haiku `max` `65.7 s` S (`n=1`/size) | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md); `codeinv.*.V0.P0` |
| Document splitting via manifest (to 55k) | ✓ Use | `0` lost in `6 of 6` (`S`, `P`, `M`, `3 × L` `54.5k`); `38.7 s` vs Haiku `max` `141.5 s` S (`n=3` L, `n=1` else) | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md); `docsplit.*.V3.P0` |
| Topic sorting via manifest (to 25.5k) | ✓ Use (review placement >15k) | Intact `6 of 6`; placement `18/18` S (`8.5k`, `n=2`), `20/20` M (`15.1k`, `n=1`), `17, 19, and 21 of 22` L (`25.5k`, `n=3`) | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md); `docreorg.*.V3.*` |
| Unit tests, renames, clear bug fixes | ✓ Use (run the tests) | Tests `1.0` (`16 of 16` mutants, `40.5 s` vs Haiku `515.2 s`, `n=1`; `dp` `0.0` when `vitest` blocked); rename `1.0` (`44.8 s`, `n=1`); bug fix `1.0` (`14.3 s`, `n=1`) | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md); `testgen`/`edit`/`bugfix` |
| Line-cited fact extraction & planted incidents (to 117k / 7 docs) | ✓ Use (spot-check key numbers) | Exact line `20/20` (S), `30/30` (L), `32/35` X (`117.3k`, `3` composite nearby, `0` fabricated); `9/9` incidents at `185.3k` (`n=1`/size) | [Doc analysis](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) |
| Fixed-form summaries & single-doc notes | ⚠ Review | Summary `1.0` (`6k–55k`), conclusions `2–3 of 3` (`n=1–2`); 1-doc notes `10/12` vs `7/12` multi-doc (`n=1`), config `4/8` vs Haiku `high` `8/8`, `3` critical errors across `6` deep notes (`2` Opus, `1` Haiku) | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md); [Ornith manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-ornith-manual.md) |
| Code from a spec & bug-text classification | ⚠ Draft only | Spec `34/34` twice `P0` (`V0`, `V2`), `26/34` (`V0.r2`), `29/34` (`V1`), `dp` `.824` hung on `a=`; bugs `.705` S / `.579` M (`n=1–3`), kind `.795/.723` vs `.718/.664`, paths `.756/.569` vs `.969/.941` | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) |
| Deep verdicts, same 4 reports vs all 6 reports | ✕ Avoid unattended | Same 4 deep: `8/12, 9/12` vs Haiku `high` `12/12, 11/12` (`2` passes). All 6 deep: `13 → 14` vs `16 → 14` of `18` (pass 2 tied `14`, `n=1`) | [Doc analysis](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) |
| Exhaustive lists, table-buried incidents, conflicts | ✕ Avoid | `340k` log: `16, 16, and 21 of 21` (`n=3`) vs Haiku `21/21` (`n=1`); `19` missed of `32` (`13` listed) vs `8–9` (`24` listed); footnotes `0/3` vs `6/6` (`6` `n=1` `0/1`, `n=3` `1/3` `V5` / `2/3` `rr3+V6`); `0` valid conflicts (`1` S, `6` X missed) vs `1/1` S, `4/4` L | [Haiku manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-haiku-manual.md); [Incident review](https://github.com/dp-craft/r9700/blob/main/campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/review-incident-recall/README.md) |
| Retyping or rewriting document prose | ✕ Avoid | Clean `6k` (`6,029` tok) took `480.5 s` (`69,235` tok); `2` cut (`600–720 s`); Haiku `max` `242.4 s`, clean (`n=1`) | [Use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) |

## Why it matters: one 117k reading batch vs 2.09M cloud subagent tokens

Suppose an agent pipeline scans seven reports (`117.3k` tokens) or queries a `130.5k`-token JSON log. Running all `17` worker tasks on remote `claude-haiku-5-5` (`max`) took `78.5 min` (`4,711,322 ms`) and `2,090,972` (`2.09M`) subagent tokens across the Haiku ledger; `2` tasks timed out on Ornith and were quarantined (`6k` prose retyping and `67k` grouping under `840 s`). Across the `15` matched pairs, Haiku `max` spent `66.4 min` (`3,983,004 ms`) and `1,719,784` (`1.72M`) tokens (`INFERRED` sums), vs `31.5 min` (`1,887.8 s`, `INFERRED`) and `0` API tokens on one local R9700.

The catch is silent failure: `Ornith 1.5` outputs clean Markdown and real cited numbers even when it skips table faults, drops a footnote caveat, flips a sign, or loops ten minutes copying a `6k` file. These two campaigns (`2026-11-04` and `2026-11-05`) separate where deterministic checks make local routing safe from where Haiku or human judgement stays required.

## Setup

Both campaigns ran on one R9700 (`32,624 MiB` VRAM, kernel `7.0.0-38-generic`) running `stilldeadcode/radiance:1.16.0` with `keptn/ornith-1.5-35b-a3b-w4a8` (`W4A8` 35B MoE, ~3B active). Native Radiance is a standalone `.rad` container (`19.74 GiB` weights, built-in `MTP` K=3), not vLLM, and differs in checkpoint and engine from July's `Ornith-1.0-35B` GGUF (`llama.cpp`); neither `Ornith-1.0-35B` nor TypeScript TDD coding for `Ornith 1.5` (forthcoming) is tested here.

Claude Code `2.1.312` drove Ornith via `local-agent.sh` (`2026-11-04`) and `ornith.sh` (`2026-11-05` `read`, `data`, `code`) against remote `claude-haiku-5-5` subagents (`low`, `medium`, `high`, `max`). Exact flags and prompt rules appear in Appendix B.

## Method

### Workloads and task briefs

1. **Multi-report extraction and blind grading (2026-11-04).** Nested report fixtures with planted fictional `needles`: `S` (`4` reports, `27.0k`), `L` (`6`, `109.1k`, prepending `2` before `S`), and `X` (`7`, `117.3k`, Ornith only), testing `shallow` vs `at depth`. `local-agent.sh` stripped `48` extra tools (`33,154 → 3,026` tokens) with a `694`-token brief (`MAX_TURNS=80`, temp `1.0`). `Ornith L` misconfigured compaction at `180,000` (`147,591`) vs `220,000` on `X` (`~185k`).
2. **Thirteen practical worker tasks (2026-11-05).** Across `S` (`6–18k`), `M` (`15–151k`), `L` (`25–340k`), `P` (`8.6k`), `HU` (`6.6k`), and code (`-`), tasks spanned `json`, `codeinv`, `docsplit`, `docreorg`, `testgen`, `edit`, `bugfix`, `impl`, `summary`, `docnotes`, `log`, `classify` (`40–160` items), and `bugs` under `V0–V3`, `P0`/`P2`, prompts (`sa`, `dp`, `dps`, `dpc`, `dpw`), `3`-session concurrency (`--max-num-seqs 3`), and `12+` recall variants (`rr3`, `V5`, `V6`, Appendix B).
3. **Speed probes (2026-11-04).** Cold unique prompts at `10k` (`10,158`), `50k` (`49,326–49,328`), and `100k` (`97,949–97,952`) tokens, `256` generated, `3` sequential requests/depth (`1` warm-up), `210 W` cap.

### Repetitions, scoring, and tie thresholds

- **Small sample sizes.** Most cells are `n=1` at temp `1.0` (repeat spread `.235` → `0.05` tie floor); `docreorg L`, `docsplit L`, `classify S/M`, `impl`, `bugs S`, `log L`, and prompt/recall checks ran `3` reps (`3` parallel sessions for prompt repeats).
- **Deterministic scoring.** Scorers checked exact-line citations, needles, `grep` paths, mutant kills, hidden tests, and zero-loss lines (two fixes in Corrections).
- **Blind grading and tie floor.** Opus scored anonymised notes (`30 + 6` pass 1; `40 + 8` pass 2 adding Haiku `medium`) on `VERDICT` (`0–3`), `CONFIG` (`0–2`, `/8` or `/12`), `Facts` (`0–5`, `/20` or `/30`), and critical errors; Haiku `high`/`max` also graded. Opus shifted `7 of 30` notes `±1` (`16 → 14` vs `13 → 14`, `3`-point swing) and Haiku disagreed on `12–14 of 40`, setting a `4 of 18` tie floor.
- **Metrics, median speedup, and quarantine.** Probe decode (`219.8 / 205.0 / 174.5`) and prefill (`13,059 / 8,029 / 5,301`) are client-clock means (`(gen − 1)/(total − ttft)`, `prompt/ttft`, `INFERRED`; server timing `219.9 / 205.4 / 175.2`). Haiku CLI times include API latency (`medium` ran `~5 h` later). Median `15`-pair `P0` speedup is `3.66×` (`docsplit.S.V3`: `141.5 vs 38.7 s`, `INFERRED`; reconciliation in Corrections); `4` timed-out arms (`classify.M.V2.P0`, `docsplit.S.V1.P0/P2`, `docreorg.S.V1.P2`) were quarantined.

## Results

All scores, times, tokens, and memory peaks are `MEASURED` from the `2026-11-04` and `2026-11-05` campaigns (mostly `n=1`) and `2026-11-04` speed probe unless tagged `INFERRED` or `CLAIMED`.

### Script-verified extraction and tool work matched Haiku at 1.0

Where `jq`, `python3`, `grep`, test runners, or a manifest script verified output, Ornith 1.5 matched Haiku `max` on paired `S` tasks (`6k–8.5k`) and the `54.5k` summary, matched Haiku `high`/`medium` on cited facts to `109.1k` (`30/30`), and finished larger unpaired `M`/`L` runs cleanly (`14.1 s` and `18.9 s` JSON, `49.1 s` and `76.0 s` inventory, `51.1–76.0 s` splits across `3` reps, `95.1–277.7 s` sorting); Haiku `max` ran only `S` on those four tasks and beat Ornith on the `340k` log (`21/21` vs `16, 16, and 21 of 21`). Tool offload cut `json.S.V3` from `48.0–88.6 s` unassisted (`V0–V2`, `1.0`) to `17.3 s` (`3.92×` faster than Haiku `67.8 s`, `INFERRED`). Two caveats: one `testgen dp` repeat scored `0.0` when `vitest` denials left it shipping `41` failing tests, and accidental `147.6k` compaction on `2207` `L` left `7/8` incidents (`9/9` at `185.3k` in `X`, where `3` composite values like `+1.94/+1.69` sat on a nearby line with `0` fabricated across `85` facts).

### Judgement, completeness, and retyping broke down silently

Without script checks, Ornith produced clean Markdown with hidden omissions, conflations, or timeouts:

| Quality dimension | Ornith 1.5 | Haiku `high` (notes) / `max` (tasks) | Failure pattern on Ornith |
|---|---|---|---|
| Verdicts, 4 deep reports (pass 1 → pass 2) | `8/12 → 9/12` | `12/12 → 11/12` (`high`) | Shallow `4` matched; gap opened at depth |
| Verdicts, all 6 deep reports (pass 1 → pass 2) | `13 → 14 / 18` | `16 → 14 / 18` (`high`) | Pass 2 tied `14`; Opus shifted `7 of 30` `±1 pt` |
| Critical errors across 6 deep notes | `3` across `6` deep notes (`2` Opus, `1` Haiku) | `0 → 1` (`high`), `1` (`medium`) | Conflated Qwen3.5 `16 tok/s` `EMULATION`, `~3%`→proof, `−4.3` sign flip |
| Incidents missed in 6 deep notes | `19` missed of `32` (`13` listed) | `8–9` missed of `32–33` (`24` listed, `high`) | Skipped faults logged inside tables |
| Footnoted exclusion (`buildcmp`) | `0/3` baseline (`1/3` `V5`, `2/3` `rr3+V6`) | `6/6` (`4–6/6` items) | Filtered footnote; `6` `n=1` `0/1`, `n=3` `1/3` (`V5`) / `2/3` (`rr3+V6`) |
| Synthesis conflicts | `0` listed (`0` valid; `1` S, `6` X missed) | `1/1` (S), `4/4` (L) (`high`) | Omitted contradictions; `X` rec `1/3` |
| Config completeness (4 reports) | `4/8` (`docnotes`, `n=1`); `6/8 → 5/8` (`2207`) | `8/8` (`high`/`medium`) | Dropped KV, context, sampler, or build |
| `340k` log classes (`log.L.V2`) | `16, 16, and 21 of 21` (`n=3`, `P0`) | `21/21` (`max`) | Missed `5` classes `2 of 3` runs; `1` `dp` (`21, 16, 0`) broke format (`0`) |
| Path recall (`bugs.V1` S / M) | `.756 / .569` | `.969 / .941` (`max`) | Dropped prose paths; `20/45` (`4` invented) L vs `44/51` X (`grep`) |
| Retyping `6k` doc (`docsplit.S.V0/V1`) | `480.5 s` (`69,235` tok); `2` cut (`600–720 s`) | `242.4 s`, clean (`max`) | Looped in `<think>`; `V3` manifest `38.7 s` |

Single-doc sessions (`2026-11-05`) lifted note verdicts from `7/12` (`4` flags) to `10/12` (`1` flag, `n=1`), though table and footnote omissions stayed. On `impl` and `bugs`, Ornith is draft-only: `impl` passed `34/34` twice in `P0` (`V0`, `V2`), then `26/34` (`V0.r2`), `29/34` (`V1`), and hung infinitely on `a=` (`dp3`, `.824`), while `bugs` beat Haiku on bug-kind labels (`.795/.723` vs `.718/.664`) yet needs `grep` for paths.

### Effort settings were inert; prompts, single-doc batching, and tool offload moved results

- **Effort levels do not exist on Ornith 1.5.** Sending `low`, `medium`, `high`, `xhigh`, and an invalid value on `/v1/chat/completions` and `/v1/messages` at temp `0` gave identical counts (`prompt=71`, `gen=591`, `reasoning_tokens=405`; Appendix B). `chat_template.jinja` checks only `enable_thinking` (`CLAIMED`); `enable_thinking: false` cut output to `26` tokens (`0` reasoning) with quality untested, so keep thinking on.
- **Coding sampler `P2` (`temp 0.6`, `presence_penalty 0`) showed no gain.** Across `7` single-run pairs, `P2` tied or trailed `P0` (`bugs .653 vs .705`, `impl .706 vs 1.0/.765`, `testgen .938 vs 1.0`) and still failed retyping (`720 s` cut / `80` turns).
- **System prompt depends on the profile.** Across `34` mixed pairs, appending the `285`-token `dp` prompt gave `0.83×` generated tokens and `29` ties overall, masking profile divergence (`Ornith manual`):

| Profile | Effect of appending `dp` prompt (`MEASURED`) | Prompt choice |
|---|---|---|
| `data` (`jq`, `python3`) | `33%` fewer tokens, score `+.02` (`9` tasks) | Append `dp` (wrapper default) |
| `code` (edit, tests, git) | `15%` fewer tokens, tie (`4` tasks). **Replacing** Claude Code's prompt cut `impl` to `1.0, .824, .382` (`.735` vs `.941` appended) and added `+36%` tokens | Append `dp` (never replace) |
| `read` (documents, logs) | `+20%` tokens, score `−.05` (`12` tasks), conclusions `6–7` vs `8–9` of `12`, more critical errors | Keep Claude Code's prompt alone |

  Replacing Claude Code's prompt with `sa` (`~2,870` vs `3,062` tokens) matched `dp` on `classify M` (`.931` vs `.925`) without fixing recall; profile add-ons (`dps`) tied `dp` on `13 of 16` tasks and were dropped.
- **`code` allow-list denials on synthetic fixtures.** Every `impl` session under `code` hit `7–15` denials (`mean 12.0` across `9` sessions) because `npx --no-install`, `node`, pipes, and compound commands were omitted and fixture `node_modules` symlinks pointed outside the worktree; widening `code` to allow `node` awaits operator approval (working flags in Appendix B).
- **Clean flags and single-doc batching.** Stripping `CLAUDE.md` and `48` extra tools (`25` Playwright tools = `20.8k`) cut prompt overhead from `33,154` to `3,026` tokens; single-doc sessions raised notes from `7/12` (`4` flags) to `10/12` (`1` flag); instructing `Grep` took `S` paths from `7/15` to `15/15`.

### Decode held 174.5–219.8 tok/s across three depths and 254 tok/s across three sessions

On the `2026-11-04` speed probe (`stilldeadcode/radiance:1.16.0`, MTP `K=3`, `210 W` cap, cold unique prompts, mean of `3` requests), `Ornith 1.5` gave:

| Prompt depth (actual tokens) | Decode (tok/s, `INFERRED` client clock) | Prefill (tok/s, `INFERRED` client clock) | TTFT (s) | Total time for 256 tokens (s) |
|---|---:|---:|---:|---:|
| `10k` (`10,158`) | `219.8` | `13,059` | `0.78` | `1.94` |
| `50k` (`49,326–49,328`) | `205.0` | `8,029` | `6.15` | `7.39` |
| `100k` (`97,949–97,952`) | `174.5` | `5,301` | `18.48` | `19.95` |

Three depths are too few for a power-law fit or projection past `100k` (four minimum). Across `67` base sessions, generation ran `89.0–240.8 tok/s`; `3` parallel sessions (`--max-num-seqs 3`) over `79` mixed arms (`7.5k–172.7k` peak context) hit `254 tok/s` aggregate vs `174 tok/s` serial (`1.46×`, `254 / 3 ≈ 85 tok/s` per session, `INFERRED`; a 4th queues).

Capacity is limited by `<think>` replay: multi-doc reads generated `82–88%` reasoning (`88.4%` S, `82.1%` L, `83.3%` X, `INFERRED`), replaying `7.4–9.2k` tokens/doc (`~56k` of `185.3k` at X compaction). Across `67` base runs, reasoning spanned `28.5%` (`json.L.V3`) to `97.5%` (`classify.S.V1`, `INFERRED`; `Ornith manual` gives `41–97%`). From `23 of 45` compactions at `187–196k` (`220,000` window), our capacity budget (`content + 9.2k × docs + 3.8k start + ~8k synthesis ≤ ~187k`, `INFERRED`) fits `~166k` for `1` doc, `~111k` for `7` docs, and `~100k` as a safe session plan (`INFERRED`).

Radiance claims all free VRAM minus `--gpu-headroom-mib` at boot: at `96 MiB` it reserved `992,288` KV tokens (`3.8` windows at `262,144`) in `45 s`. Agent runs peaked at `29,239–29,914 MiB` VRAM (`43–91 MiB` GTT) across `79` parallel arms and `32,059–32,539 MiB` (`87–300 MiB` GTT) across all `2026-11-05` single-stream runs (`67` base + `23` prompt arms), with `0` spills or drops. At `96 MiB` headroom the speed probe hit `32,511 MiB` (`113 MiB` free), and Chrome plus GNOME Shell crashed `7 min` later (`INFERRED` VRAM cause). Raising headroom to `596 MiB` (starter) or `2048 MiB` (recommended, `unmeasured`) shrinks KV capacity from `11.37 GiB` to `~9.5 GiB` (`~3.1` windows, `INFERRED`).

### Haiku complements Ornith on completeness, and fails in its own ways

Remote `claude-haiku-5-5` closed every completeness gap in the Quality table above while running `1.1×` to `12.7×` slower in wall time across the `15` matched `P0` pairs (`3.66×` median, `INFERRED`, API latency included).

As a blind grader against Opus pass 2 across `40` notes, Haiku works as a first-pass error screen, not an unattended referee: of `6` critical flags only Haiku `high` raised, `1` was real (Ornith's reversed `−4.3` sign) and `5` were false alarms, while Haiku missed `2` real critical flags Opus caught. Haiku `high` agreed on `26 of 40` exact verdicts and averaged `0.30` stricter (`11` vs Opus's `14 of 18`).

Haiku also carries three effort traps (`2026-11-04` and `Haiku manual`):
- **`effort: low` broke structured parsing at scale.** Matched `high` at `S` with `42%` fewer tokens (`13,660` vs `23,484`, `INFERRED`), then merged number and meaning on all `30 of 30` `FACT` lines at `L`, breaking the line parser.
- **`effort: medium` traded incident recall for paths.** Used `16–25%` fewer tokens (`17.7k / 31.0k` vs `23.5k / 36.7k`, `INFERRED`) and led on paths (`43/45` vs `39/45`), but missed `13` incidents (`high`: `9`) with `1` critical error.
- **`effort: max` hung on multi-file batches.** On one `4`-file run (`844` lines), `max` burned `128,000` thinking tokens across `4` attempts without writing output; `high` itself made `1` critical error and missed `8–9` incidents of `32–33`.

## Why it happens: extended thinking burns context, while relevance filtering drops caveats

Two mechanisms explain why Ornith matches Haiku on script-checked work yet fails silently on open-ended tasks.

First, extended thinking dominates runtime and context, while tool offload and manifest scripts shrink them differently. On multi-doc reads, `82–88%` (`INFERRED`) of generated tokens were `<think>`, reaching `97.5%` (`INFERRED`) on `classify` because Ornith drafts inside thinking and Radiance replays prior-turn thinking every turn (`7.4–9.2k` tokens/doc):
- **Tool offload (`jq`/`python3` on `json.V3`):** dropped reasoning share from `64.0–79.2%` (`INFERRED`, `V0–V2` S) to `28.5–35.7%` (`INFERRED`), cutting S generated tokens from `13,358` (`8,547` reasoning) to `3,403` (`1,214`) for a `3.8×` speedup (`64.9 → 17.3 s`, `INFERRED`).
- **Manifest scripts (`docsplit.V3`):** kept reasoning share at `62.2–67.9%` (`INFERRED` across `6` runs), yet delegating byte moves cut generated tokens from `69,235` (`81.4%` reasoning, `INFERRED`) to `6,358` (`4,243`) for a `12.4×` speedup (`480.5 → 38.7 s`, `INFERRED`). Retyping `6k` prose forced `69,235`-token reasoning loops.

Second, Ornith's omissions stem from relevance filtering and multi-doc conflation, not numeric invention. Across `85` scored `FACT` lines, Ornith invented `0` numbers, yet missed `19` of `32` incidents and `0/3` footnoted exclusions even with `grep` and skeptical prompts: it judged footnotes outside the `INCIDENT` rule. Replacing Claude Code's prompt with `rr3` plus brief revision (`V6`, Appendix B) moved the exclusion to `2/3` (`n=3`, a lead only). Mixing reports in one window coincided with cross-arm conflation (`16 tok/s` `EMULATION`) and sign reversal (`−4.3`).

## Limits, and what each gap changes

- **Mostly `n=1` at temp `1.0`.** *What it changes:* repeat spread reached `.235`, so treat gaps under `0.05` and `4 of 18` as ties and use this for checkability routing rather than ranking (multi-rep runs cover only `docsplit.V3`, `docreorg.L.V3`, `log.L`, and prompt/recall checks).
- **Prompt, tool, and effort asymmetry.** *What it changes:* Haiku subagents started at `43.7k` tokens vs `3.0–3.8k` on Ornith; matching prompts (`sa`/`dp`) closed `classify M` (`.925–.931`) without fixing footnote recall (`0/3`).
- **Haiku wall times include API latency (`medium` ran `~5 h` later).** *What it changes:* never cite `3.66×` as GPU-vs-API throughput; it measures observed wait time here.
- **Repo-report and synthetic English fixtures (plus one `6.6k` Hungarian doc).** *What it changes:* real repos without external `node_modules` symlinks should reduce `code` denials (`INFERRED`), while unfamiliar prose needs verification.
- **Three cold probe depths (`10k`, `50k`, `100k`).** *What it changes:* no power-law curve fit or projection past `100k`, and prefix reuse on Radiance is unmeasured.
- **No TypeScript TDD score for `Ornith 1.5`.** *What it changes:* synthetic `impl`/`testgen` scores do not establish coding quality (benchmark forthcoming).
- **Thinking-off (`26` vs `591` tokens) and `--thinking-token-budget` untested.** *What it changes:* keep `enable_thinking: true` until quality is measured.
- **Desktop VRAM headroom and `radiance:2.3.0`.** *What it changes:* `96 MiB` crashed Chrome/GNOME (`596 MiB` starter, `2048 MiB` recommended unmeasured), and `1.16.0` results are untested on `2.3.0`.

## Recommendation

For splitting agent work between `keptn/ornith-1.5-35b-a3b-w4a8` on native Radiance `1.16.0` (one 32 GB R9700) and `claude-haiku-5-5`:

1. **Route by checkability.** Send JSON/log queries (`jq`/`python3`), Python inventories, manifest splits (`V3`), line-cited fact pulls, mechanical edits, and test generation (run with a timeout) to `Ornith 1.5`. Keep exhaustive lists, footnoted sweeps, synthesis, prose retyping, and unreviewed verdicts on Haiku `high` or human review.
2. **Keep `P0` (`temp 1.0`, `presence_penalty 1.5`) and `enable_thinking: true`.** Do not rely on effort flags.
3. **Match prompt to profile.** Append `dp` (Appendix B) on `data` and `code` only; keep Claude Code's prompt alone on `read`; never replace it on `code`.
4. **Strip bloat, scope tools per profile, and require `Grep` for paths.** Pass `--strict-mcp-config --setting-sources "" --disable-slash-commands`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, and `MAX_TURNS=80`, plus `--tools "Read,Grep,Glob,Write"` on `read` (instructing `Grep` before path extraction), `--tools "Read,Grep,Glob,Write,Bash"` with `--allowedTools "Read,Grep,Glob,Write,Bash(jq:*),Bash(python3:*)"` on `data`, and `--tools "Read,Grep,Glob,Write,Edit,Bash"` with the test/git allow-list (Appendix B) on `code`.
5. **Batch at `~100k` tokens (`INFERRED`) and isolate conclusions.** Use `1` doc per session when conclusions matter; run `3` parallel sessions (`1.46×`, `INFERRED`) only for throughput batches.
6. **Guard Haiku calls and the desktop.** Default Haiku to `high` (avoid `low` on large `FACT` parses and `max` on multi-file batches), spot-check critical flags, and set `--gpu-headroom-mib` above `96` (`2048` recommended) on desktop-shared GPUs.

## Reproduce

All data, scoring scripts, fixture generators, and reports are public in [dp-craft/r9700](https://github.com/dp-craft/r9700):
- Reports: [2026-11-04 doc analysis](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) · [2026-11-05 use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) · [2026-11-06 Ornith manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-ornith-manual.md) · [2026-11-06 Haiku manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-haiku-manual.md) · [2026-11-04 Radiance probe](https://github.com/dp-craft/r9700/blob/main/docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md).
- Campaigns: [`2026-11-04-2207-docanalysis-ornith-vs-haiku`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku) and [`2026-11-05-0320-ornith-usecases`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases). Companion articles on agent harness drivers, measurement rules, TypeScript coding quality for `Ornith 1.5`, and the closing stack table are forthcoming.

## Corrections

Condensed `2026-12-02` (no measurement changes). Speedup-median reconciliation: the `2026-11-05` report cited a `3.9×` median across `15` paired arms without listing the pairing; recomputing directly across the `15` matched default `P0` pairs from the committed Haiku ledger and use-case summary yields `3.66×` (`docsplit.S.V3`: `141.5 vs 38.7 s`, `INFERRED`, right below `edit` at `3.89×` and `json.S.V3` at `3.92×`). Pre-draft `2026-11-23` source errata followed throughout: `Ornith manual`'s per-profile `dp` rule (`data` and `code` only; `read` keeps Claude Code's prompt alone) supersedes `2026-11-05`'s `"every profile"` wording, and `Haiku manual` prints all three `340k` log scores (`16, 16, and 21 of 21`) rather than `"16 of 21"`. During `2026-11-04`–`06`, two scorer bugs and one gate were fixed and rescored: `score.py` disallowed multi-line `FACT` matches (exposing `18` of Haiku `low L`'s `30 of 30` malformed lines), `impl` used `34` hidden tests instead of `35`, and `buildcmp` added `L24` beside footnotes `L52` and `L64`.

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

**Prompt and brief variant abbreviations across the worker campaigns:**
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
