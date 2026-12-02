<!-- article
id: S6.2
version: 2
updated: 2026-12-02
published: none
skeleton: docs/analysis/series-s6-local-in-practice.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# What to Hand a Free Local 35B Model, and What to Keep on Claude Haiku

**Routing Claude Code Sub-Tasks Between Local Ornith 1.5 on One AMD R9700 and Remote Claude Haiku**

*Peter Dajka · 2026-12-02 · independent, self-purchased hardware*

Routing Claude Code sub-tasks to a free local model on one self-purchased 32 GB AMD R9700 cuts cloud API bills. Across 67 finished use-case sessions and three multi-report batches (mostly n=1 per condition), `Ornith 1.5` (`keptn/ornith-1.5-35b-a3b-w4a8` on native `stilldeadcode/radiance:1.16.0`) put 32 of 35 extracted facts on the exact cited line at 117.3k tokens with zero fabricated numbers.

Over 15 matched pairs, local runs spent 0 API tokens instead of 1.72M `claude-haiku-5-5` tokens and cut median wall time 3.66× (API latency included). The catch is silent failure: without an automated check, `Ornith 1.5` emits clean Markdown that skips table-only faults, drops footnotes, flips a conclusion's sign, or loops ten minutes retyping a 6k file.

The rule is checkability. Hand local `Ornith 1.5` jobs verified by `jq`, `python3`, `grep`, tests, or manifest scripts; keep exhaustive lists, footnoted sweeps, synthesis, prose rewrites, and unreviewed verdicts on `claude-haiku-5-5` (`high`) or human review.

**Legend (mostly n=1; gaps <0.05 or <4/18 tie):** `S` 6k–27k (4 docs), `M` 15k–151k, `L` 25k–340k (6 docs), `X` 117.3k (7 docs), `P` 8.6k preamble, `HU` 6.6k Hungarian, `-` code.
**Briefs/Arms:** `V0` task, `V1` rules, `V2` `grep`/check, `V3` manifest/script · `P0` (`temp 1.0`, `presence_penalty 1.5`), `P2` (`temp 0.6`, `0`), `dp` 285-tok (`data`/`code`) · Opus 0–3/report.

| Job & Scope | Verdict | `keptn/ornith-1.5-35b-a3b-w4a8` (`Radiance 1.16.0`) | `claude-haiku-5-5` (`max` / `high`) | Sample & Note |
|---|---|---|---|---|
| JSON (`jq`/`python3`, to 130.5k) | ✓ Use | 1.0 S (17.3 s), M (14.1 s), L (18.9 s) | 1.0 S (67.8 s, `max`) | n=1/size; 3.92× S |
| Python inventory (to 87.5k) | ✓ Use | 1.0 S (10.0 s), M (49.1 s), .995 L (76.0 s) | 1.0 S (65.7 s, `max`) | n=1/size |
| Manifest split (to 54.5k) | ✓ Use | 0 lost 6 of 6 (S 38.7 s, L 51.1–76.0 s) | 0 lost S (141.5 s, `max`) | n=3 L; 3.66× median |
| Topic sort (to 25.5k) | ✓ Use *(review >15k)* | Intact 6 of 6; 18/18 S, 20/20 M, 17, 19, 21 of 22 L | Intact 18/18 S (`max`) | n=2 S, n=1 M, n=3 L |
| Tests, edits, clear bug fixes | ✓ Use *(run tests)* | Tests 1.0 (16 mutants, 40.5 s); edit 44.8 s; fix 14.3 s | 1.0 all 3 (`testgen` 515.2 s) | n=1 (`testgen` repeated) |
| Line-cited facts (to 117.3k) | ✓ Use *(spot-check)* | Exact 20/20 S, 30/30 L, 32/35 X (0 fabricated); 9/9 needles | 20/20 S, 30/30 L (`high`/`medium`) | n=1/size; 3 nearby X |
| Summaries & 1-doc notes | ⚠ Review | Summary 1.0 (6k–55k), 2–3/3; 1-doc 10/12 vs 7/12; config 4/8, 6/8→5/8 | Summary 1.0, 2–3/3; config 8/8 | n=1–2; 3 critical errors |
| Spec code & bug triage | ⚠ Draft only | Spec 34/34 twice (`V0`/`V2`), 26/34, 29/34, hung `a=`; bugs .705/.579 | Spec 34/34; bugs .699/.706 | n=1–3; weak paths |
| Deep verdicts (4 vs 6 reports) | ✕ Avoid unattended | 4 deep: 8/12 → 9/12; 6 deep: 13 → 14 of 18 | 4 deep: 12/12 → 11/12; 6 deep: 16 → 14 of 18 | 2 passes (n=1); 4 of 18 floor |
| Lists, footnotes, conflicts, paths | ✕ Avoid | 340k log 16, 16, 21 of 21; 19/32 missed; 0/3 footnotes; 0 conflicts; paths .756/.569 | 340k log 21/21; 8–9 missed; 6/6 footnotes; 1/1 S, 4/4 L; paths .969/.941 | n=3 (`log.L`, `V5`/`V6`) |
| Retyping prose (6k doc) | ✕ Avoid | Clean once 480.5 s (69,235 tok); 2 cut (600–720 s) | Clean 242.4 s (`max`) | n=1; `<think>` loops |

## Why Cost and Checkability Split the Workload

Across 17 baseline arms, `claude-haiku-5-5` (`max`) burned 78.5 min and 2.09M tokens. Over 15 matched pairs (excluding 2 local 840 s timeouts: 6k retyping, 67k bug clustering), Haiku took 66.4 min and 1.72M tokens (derived) vs 31.5 min (derived) and 0 API tokens locally — 3.66× median speedup (1.1×–12.7×, derived, API latency included).

## Where Local Ornith 1.5 Matches Cloud Haiku

**Goal:** Show how script offload and line-cited prompts preserve accuracy at depth.

Offloading deterministic steps to `jq`, `python3`, or manifest scripts removed size drift and matched Haiku `max` on paired 6k–8.5k jobs and the 54.5k summary. Unassisted `json` dragged at `S`, whereas `V3` ran flat through `L`; `docsplit.V3` lost zero lines over 6 runs, and `docreorg.V3` kept content intact while sorting drifted above 15k.

Edits and line-cited facts also held locally within two bounds: one `testgen dp` repeat hit 0.0 after `vitest` denials left 41 failing tests, accidental 147.6k compaction (180,000 window) on `L` left 7/8 needles before `X` hit 9/9 at 185.3k, and 3 `X` misses sat next to composite numbers like `+1.94/+1.69` (0 fabricated over 85 lines).

| Scaling Test | `S` | `M` | `L` / `X` | Behavior |
|---|---|---|---|---|
| `json.V3` (`jq`/`python3`) | 8.1k: 1.0 (17.3 s) | 40.5k: 1.0 (14.1 s) | 130.5k: 1.0 (18.9 s) | Flat vs 48.0–88.6 s raw |
| `codeinv.V0` (`python3`) | 7.6k: 1.0 (10.0 s) | 35.8k: 1.0 (49.1 s) | 87.5k: .995 (76.0 s) | Near 1.0 to 87.5k |
| `docsplit.V3` / `docreorg.V3` | 6.0k: 38.7 s / 8.5k: 18/18 | 15.1k: 20/20 (95.1 s) | 54.5k: 51.1–76.0 s / 25.5k: 17, 19, 21 of 22 (to 277.7 s) | Byte moves flat; sort drifts >15k |
| Line-cited facts & needles | 27.0k: 20/20, 4/4 | — | 109.1k: 30/30, 7/8 / 117.3k: 32/35, 9/9 | Citations hold at 185.3k |

**Takeaway:** Offload math and byte moves to scripts, spot-check composite values, and wrap generated tests in timeouts.

## Where Local Judgement and Completeness Fail Silently

**Goal:** Locate open-ended tasks where `Ornith 1.5` hides omissions, sign flips, or stalls inside clean Markdown.

On 4 deep reports, blind Opus passes put Ornith behind Haiku `high`; adding 2 simpler reports tied all 6 at 14 of 18 in pass 2, inside our 4 of 18 noise floor (Opus shifted 7 of 30 notes by 1 pt; Haiku disagreed on 12–14 of 40). Across 6 deep notes, Ornith made 3 critical errors (2 Opus, 1 Haiku): conflating Qwen3.5's ~16 tok/s `EMULATION` rate onto Ornith, calling ~3% noise real, and flipping a −4.3 sign.

Standalone open-ended tasks failed quietly too: `dp` broke `log.L` formatting, `bugs` dropped paths without `Grep` (20/45 with 4 invented at `L` vs 44/51 at `X`; kind .795/.723 vs .718/.664), `impl` hung on `a=` (`.824`), and retyping 6,029 tokens stalled twice in thinking loops after 1 clean run.

| Failure Mode | Local Ornith 1.5 | Remote Haiku (`high` / `max`) | Guard |
|---|---|---|---|
| Deep verdicts (4 / 6 reports) | 8/12, 9/12 / 13 → 14 of 18 | 12/12, 11/12 / 16 → 14 of 18 (`high`) | Review conclusions |
| Incidents & footnotes (`buildcmp`) | 19 missed of 32; 0/3 footnotes (6 at 0/1; `V5` 1/3, `rr3+V6` 2/3, 12+ tries) | 8–9 missed of 32–33; 6/6 footnotes (4–6/6 each) | Route to Haiku `high` |
| Conflicts & configs | 0 valid (missed 1 S, 6 X; X rec 1/3); config 4/8 & 6/8 → 5/8 | 1/1 S, 4/4 L; config 8/8 (`high`/`medium`) | Synthesize on Haiku |
| 340k log & `bugs` paths | `log.L`: 16, 16, 21 of 21 (`dp`: 21, 16, 0); paths .756 / .569 | `log.L`: 21/21 (`max`); paths .969 / .941 (`max`) | Require `Grep`; check counts |

**Takeaway:** Keep `impl` and `bugs` draft-only under tests and `Grep`, and avoid local unattended lists, footnotes, synthesis, or retyping.

## Harness Rules: Why Effort Flags Fail and Profiles Diverge

**Goal:** Separate flags that change tokens and accuracy from inert settings.

Effort flags are inert: `low`, `medium`, `high`, `xhigh`, and an invalid value at temp 0 emitted identical counts (71 prompt, 591 gen, 405 reasoning). `chat_template.jinja` checks only `enable_thinking` (off = 26 tokens, 0 reasoning, untested); `P2` (temp 0.6, 0) tied or trailed `P0` across 7 pairs (`bugs` .653 vs .705, `impl` .706 vs 1.0/.765, `testgen` .938 vs 1.0) and hit the 720 s / 80-turn retyping cap.

Dropping `CLAUDE.md` and 48 extra tools (25 Playwright = 20.8k) cut prompts 33,154 → 3,026 tokens (33.2k → 3.0k), `MAX_TURNS=80` cleared caps, `Grep` doubled `S` paths (7/15 → 15/15), and 1-doc runs raised notes 7/12 (4 flags) → 10/12 (1 flag, n=1). Appending `dp` (285 tok; 0.83× tokens, 29/34 ties) split by profile (`sa` ~2,870 vs 3,062 tok tied `classify M` .931 vs .925; `dps` 60–111 tok tied 13 of 16); `impl` averaged 12.0 denials (7–15, 9 runs) on missing `node`/`npx --no-install`/pipe rules and external `node_modules` symlinks.

| Profile | Tool Scope (`--tools` / `--allowedTools`) | Appending `dp` (285 tok) | Prompt Rule |
|---|---|---|---|
| `data` | `Read,Grep,Glob,Write,Bash` (`jq:*`, `python3:*`) | −33% tokens, +.02 (9 tasks) | Append `dp` (default) |
| `code` | `Read,Grep,Glob,Write,Edit,Bash` (test/git list) | −15% tokens, tie (4 tasks); replacing cut `impl` .735 (1.0, .824, .382) vs .941 (+36% tok) | Append `dp` (never replace) |
| `read` | `Read,Grep,Glob,Write` | +20% tokens, −.05 (12 tasks); conclusions 6–7 vs 8–9/12; more errors | Keep Claude Code prompt |

**Takeaway:** Keep `P0` and thinking on, strip bloat (33.2k → 3.0k), run 1 doc per note, and append `dp` only on `data` and `code`.

## Speed, Memory, and the Two Mechanisms Behind the Split

**Goal:** Bound single-card speed and VRAM and explain the two mechanisms splitting outcomes.

Cold probes (`2026-11-04`, 210 W cap, `MTP` `K=3` at 50.0% accepted, mean of 3) gave these client rates (server decode 219.9, 205.4, 175.2 tok/s); 3 depths cannot justify extrapolating past 100k.

| Depth (actual tokens) | Decode (tok/s, derived) | Prefill (tok/s, derived) | TTFT (s) | Total 256 tok (s) |
|---|---:|---:|---:|---:|
| 10k (10,158) | 219.8 | 13,059 | 0.78 | 1.94 |
| 50k (49,326–49,328) | 205.0 | 8,029 | 6.15 | 7.39 |
| 100k (97,949–97,952) | 174.5 | 5,301 | 18.48 | 19.95 |

Base generation spanned 89.0–240.8 tok/s (67 runs); 3 parallel sessions (`--max-num-seqs 3`, 79 arms) hit 254 vs 174 tok/s serial (1.46× derived, ~85 tok/s each; 4th queues).

At `--gpu-headroom-mib 96`, Radiance allocated 992,288 KV tokens (3.8 windows at 262,144): agents hit 29,239–29,914 MiB parallel (43–91 MiB GTT) and 32,059–32,539 MiB single (87–300 MiB GTT, 0 spills), while the probe hit 32,511 MiB (113 MiB free) before Chrome/GNOME crashed 7 min later (inferred VRAM squeeze; 596 or 2048 MiB shrinks KV 11.37 → ~9.5 GiB, ~3.1 windows, derived).

1. **Thinking replay saturates context and time.** Multi-doc reads spent 82–88% of output inside `<think>` (88.4% `S`, 82.1% `L`, 83.3% `X` derived; 28.5%–97.5% over 67 runs, 41–97% manual), replaying 7.4–9.2k tok/doc (~56k of 185.3k at `X`). From 23 of 45 compactions at 187–196k (220,000 window), `content + 9.2k × docs + 3.8k + ~8k` ≤ ~187k (derived) sets safe caps around ~166k (1 doc), ~111k (7 docs), or ~100k. Script offload cuts `<think>` volume: `json.V3` dropped reasoning 64.0–79.2% → 28.5–35.7% (3.8× less output, 64.9 → 17.3 s), while `docsplit.V3` held 62.2–67.9% (6 runs) yet cut output 12.4× (480.5 → 38.7 s).
2. **Relevance filtering and mixing drop caveats.** Ornith fabricated 0 numbers across 85 `FACT` lines, yet ignored table faults and footnotes (0/3) as outside `INCIDENT` until `rr3+V6` hit 2/3 (n=3, lead only); mixing files coincided with `EMULATION` (16 tok/s) conflation and the −4.3 sign flip.

**Takeaway:** Speed comes from keeping math and file bytes outside `<think>`, not tuning effort flags.

## Haiku's Own Effort Traps and Grader Limits

**Goal:** Keep remote `claude-haiku-5-5` reliable on escalations and screening.

Haiku closed gaps at 1.1×–12.7× slower wall time (3.66× median, API latency included; `medium` ran ~5 hours later). Blind-grading 40 notes vs Opus pass 2, Haiku `high` matched 26 verdicts and scored 0.30 stricter (11 vs 14 of 18), flagging 1 real error (−4.3 sign) beside 5 false alarms and missing 2 real flags.

| Effort | Tokens (`S` / `L`) | Tradeoff / Failure | Rule |
|---|---|---|---|
| `low` | 13,660 / 25.4k (42% fewer `S`, derived) | Merged 30 of 30 `FACT` lines at `L` | Avoid on big parses |
| `medium` | 17.7k / 31.0k (16–25% fewer, derived) | Best paths (43/45 vs 39/45), 13 misses, 1 error | Path pulls only |
| `high` | 23.5k / 36.7k | Best 4-deep (12/12, 11/12), 8–9 misses, 1 error | Default escalation |
| `max` | Not isolated on all notes | Hung on 4-file (844-line) job at 128,000 thinking tok (4 tries) | Single-doc / finalist |

**Takeaway:** Default Haiku to `high`, keep `low` off big parses and `max` off multi-file batches, and verify critical flags against source lines.

## Practical Routing Recipe

1. **Route by checkability.** Send `jq`/`python3` queries, inventories, `V3` splits, line-cited facts, edits, and timed tests to `Ornith 1.5`; route lists, footnotes, synthesis, rewrites, and verdicts to Haiku `high` or human review.
2. **Keep `P0` and thinking on.** Set `temp 1.0`, `presence_penalty 1.5`, `enable_thinking: true`; ignore effort flags.
3. **Strip bloat and scope `--tools`.** Pass `--strict-mcp-config --setting-sources "" --disable-slash-commands`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, `MAX_TURNS=80`; append `dp` on `data` (`--tools "Read,Grep,Glob,Write,Bash"`, `jq`/`python3`) and `code` (`--tools "Read,Grep,Glob,Write,Edit,Bash"`, test/git allow-list); keep Claude Code's prompt on `read` (`--tools "Read,Grep,Glob,Write"`, `Grep` required; Appendix B).
4. **Cap context at ~100k tokens (estimated).** Batch 1 doc per note; use 3 parallel sessions (1.46× derived) for throughput.
5. **Protect Haiku and desktop.** Default Haiku to `high`, verify flags, raise `--gpu-headroom-mib` above 96 (2048 MiB unmeasured) on display GPUs.

## Limits & Open Questions

- **Mostly n=1 at temp 1.0:** Repeat spread hit .235; gaps <0.05 and <4/18 tie (`docsplit.V3`, `docreorg.L.V3`, `log.L`, prompt/recall repeated).
- **Harness asymmetry:** Haiku started at 43.7k tokens vs 3.0–3.8k locally; matched prompts (`sa`/`dp`) closed `classify M` (.925–.931) without fixing 0/3 footnotes.
- **API latency:** Speedups (3.66× median) include network latency; `medium` ran ~5 hours later.
- **Fixtures & language:** Repo reports, synthetic English tasks, and one 6.6k Hungarian summary; repos without external `node_modules` symlinks should cut `code` denials (estimated).
- **3 probe depths (10k, 50k, 100k):** Too sparse to fit past 100k; prefix caching untested.
- **No TypeScript TDD score yet:** Synthetic `impl`/`testgen` runs do not settle coding quality for `Ornith 1.5` (distinct from `Ornith-1.0-35B`).
- **Untested toggles:** Thinking-off (26 vs 591), `--thinking-token-budget`, `radiance:2.3.0` (promoted 2026-11-27).
- **Desktop headroom:** 96 MiB crashed Chrome/GNOME (596 MiB starter, 2048 MiB unmeasured).

## Methodology, Hardware & Disclosures

Every number was measured on our R9700 (or logged remotely) unless marked derived, estimated, or vendor-claimed, matching committed campaigns and the repository's number ledger.

| Layer | Specification (2026-11-04 to 2026-11-06) |
|---|---|
| **GPU** | Self-purchased AMD Radeon AI PRO R9700 (`gfx1201`), 32,624 MiB VRAM (32 GB vendor), 210 W cap (logged 2026-11-04; unlogged 2026-11-05), PCIe 8 GT/s x16 |
| **Host & OS** | 31 GB RAM, 4.7 GiB swap, `powersave` governor, Ubuntu 24.04, kernel `7.0.0-38-generic` |
| **Local Engine** | `stilldeadcode/radiance:1.16.0` (`sha256:b1017ce0e615…`, `.rad`, superseded 2026-11-27 by 2.3.0), `--max-model-len 262144`, `fp8` KV, `MTP` `K=3` (50.0% accepted), `--max-num-batched-tokens 2048`, `--max-num-seqs 3`/`8`, `--gpu-headroom-mib 96` |
| **Model & Sampler** | `keptn/ornith-1.5-35b-a3b-w4a8@cfed0f8f` (19.74 GiB, 35B MoE / ~3B active), `P0` (`temp 1.0`, `top_p 0.95`, `top_k 20`, `presence_penalty 1.5`, `min_p 0.00`), `enable_thinking: true` |
| **Client & Remote** | Claude Code 2.1.312 headless (`MAX_TURNS=80`, compact 180,000 on `L` by mistake vs 220,000 on `X`; `read`/`data`/`code`) vs `claude-haiku-5-5` (`low`/`medium`/`high`/`max`) |

Cold probes (10k/50k/100k, 256 gen, 1 warm-up) ran separately from 67 finished arms, 23 repeats, and 3 batches across 2 blind Opus passes plus Haiku `high`/`max`; 4 timed-out arms (`classify.M.V2.P0`, `docsplit.S.V1.P0`, `docsplit.S.V1.P2`, `docreorg.S.V1.P2`) were quarantined.

**Disclosure:** Self-purchased hardware by Peter Dajka (`dp-craft`), zero affiliation with AMD, Anthropic, Radiance, or model publishers. Independent harnesses and conclusions; LLM-assisted drafting (Claude) used committed reports in [`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700), with full human editing, verification, and ownership by Peter Dajka (`dp-craft`).

## Corrections

Restructured 2026-12-02 (unchanged data). Speedup reconciliation: 2026-11-05 stated 3.9× over 15 pairs without listing them; recomputing the 15 matched `P0` pairs yields 3.66× (`docsplit.S.V3`: 141.5 vs 38.7 s, derived, below `edit` 3.89× and `json.S.V3` 3.92×). Pre-draft 2026-11-23 errata: `dp` goes on `data`/`code` only (`read` keeps Claude Code's prompt, replacing "every profile"), and Haiku `log.L` ran 16, 16, and 21 of 21 (not "16 of 21"). Scorer fixes (2026-11-04 to 2026-11-06): rejected multi-line `FACT` matches (exposing 18 of `low L`'s 30 of 30 errors), divided `impl` by 34 tests not 35, and added `L24` to `buildcmp`.

## Reproduce

Scripts, campaigns, and reports live in [`github.com/dp-craft/r9700`](https://github.com/dp-craft/r9700): [doc analysis](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md) · [use cases](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-05-0814-ornith-use-cases.md) · [Ornith manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-ornith-manual.md) · [Haiku manual](https://github.com/dp-craft/r9700/blob/main/docs/findings/workers/2026-11-06-0930-haiku-manual.md) · [Radiance probe](https://github.com/dp-craft/r9700/blob/main/docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md); campaigns [`2026-11-04-2207-docanalysis-ornith-vs-haiku`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku) and [`2026-11-05-0320-ornith-usecases`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases). Forthcoming articles cover harness drivers, measurement rules, TypeScript coding, and the stack table.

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
