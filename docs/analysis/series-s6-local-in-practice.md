# Series S6 — Local models in practice: article skeletons

**Updated 2026-11-23** after the errata pass on the source reports (CANDIDATES §4 tags; markers dated 2026-11-23 in the reports).

**Date:** 2026-11-23. **Plan:** `2026-11-23-0830-article-series-analysis.md` §3.6 (tiers, errata and measurements are defined there). Every number below is copied from `docs/articles/CANDIDATES.md`, `docs/articles/TOPIC-MAP.md`, the plan's digests or the named source section, which was opened for each figure in a key-numbers table; nothing was recomputed.

## Series card

- **Reader:** people who build agent harnesses on local models, and operators who split work between a free local model and a paid API.
- **Arc:** Real Claude Code review sessions on a local 27B showed that the token bill follows step count, chat template and reasoning-replay policy, not how densely the model thinks (S6.1). The worker campaigns then showed which jobs a free local 35B-A3B does reliably, namely the ones a script can check, and which it does not (S6.2). S6.3 closes all seven series with the configuration we would run today, one measured result and one limit per line.
- **Reading order** (development): S6.1 → S6.2 → S6.3. **Publishing order** (AN §5): S6.2 (#5) → S6.1 (after the first ten, 10th in that list) → S6.3 (last of all posts). S6.2 can stand alone; S6.1 waits for repeated runs, and S6.3 waits for S4.3 and S3.2.
- **Link chain:** S5.4 → S6.2 · S6.2 → S6.1, S6.3 · S5.3 ↔ S6.1 (Cactus δ 0 is S6.1's precondition) · S6.1 → S6.3 · S4.3 and S3.2 → S6.3 · every post → S1.1 (setup and rules).
- **Every post repeats** (beyond AN §6.1): the agent harness and its env (Claude Code `AUTO_COMPACT_WINDOW 180000`, `PCT_OVERRIDE 85`, `MAX_THINKING_TOKENS 0`, `MAX_OUTPUT_TOKENS 64000`, as recorded in 2026-10-31 agentic-thinking-volume-and-levers); chat template file and sha (froggeric v22.5, sharp, sharp-sly2, dp-sharp); reasoning-replay policy (keep-all or k=1); Cactus δ and Sly image tag; the brief id (W2-08 step A) and the grader (blind Opus, number of passes); for workers: `radiance:1.16.0`, `keptn/ornith-1.5-35b-a3b-w4a8@cfed0f8f`, MTP K=3, the profile (`data`/`code`/`read`), brief version (V0–V3), Haiku 5.5 and its effort level; **n per arm** in every table. Ornith 1.5 is never Ornith-1.0-35B.

---

## S6.1 — Agentic token cost is set by steps and templates, not thinking density
**Tier:** C (L) · **Sources:** C15, T18 · **Publishing slot:** after the first ten (10th in AN §5's tail list) · **Size:** long form ~110 lines, teaser ~1,500 chars
**Hook:** We swapped one file, the chat template, on the same server and the same model. Thinking fell 38% and tool calls 35% in a real code review, and the review was no worse.
**Thesis:** In real Claude Code review sessions thinking per tool call is flat across models and servers; the number of steps, the chat template and the reasoning-replay policy set the token bill.

**Outline** (departs from C15: the n=1 sessions become the pilot section, and the result section rests on the repeated runs; replay is framed against the external `CLAIMED` keep-newest result, which points the other way)
1. *The precondition* — at Sly's default Cactus δ 0.5 0 of 3 briefs finished (777 of 1,067 windows looping) (`MEASURED`, 2026-10-30 dpf-brief-fix-heretic-vs-redhat); everything below is δ 0. Links to S5.3.
2. *Thinking per call is flat* — 3,453 chars per tool call (Q4_K_XL) vs 3,043–3,641 (RedHat), spread within RedHat larger than the gap (`MEASURED`, 2026-10-31 agentic-thinking-volume-and-levers, Consequences 1).
3. *Steps drive the bill* — steps 70 / 80 / 100 / 155 (same doc); total thinking ≈ steps × ~3.3k chars. Noise floor: two arms with an identical sampling distribution differed 20% in steps (100 vs 80) (`MEASURED`, same doc, Consequences 2).
4. *The template* — one-file swap: thinking 304k vs 489k chars, tool calls 101 vs 156 (`MEASURED`, 2026-10-31 redhat-sharp-w208-blind); with templates equal the Q4_K_XL vs RedHat gap shrinks from −51%/−55% to −20%/−30% (`INFERRED`, 2026-10-31 q4kxl-sharp-w208-blind). To be measured: 4 reps per arm, sharp vs froggeric.
5. *Replay policy* — keep-newest (k=1) raised total processed tokens 638,197 vs 433,202 (+47%) and re-derived 8.5% of identifiers (`MEASURED`, 2026-10-31 redhat191-sharpsly2-w208-blind); the k=1 arm hit the 3600 s cap without a review. External: keep-newest 25/32 vs keep-all 22/32 (`CLAIMED`, vendor-internal, 2026-10-31 preserved-thinking-how-much-to-keep).
6. *Compaction is our own setting* — trigger 136.0–142.7k (`MEASURED`) vs the formula 0.85 × (180000 − 20000) (`INFERRED`), 2026-10-31 quantization-reasoning-length-compaction-variance.
7. *How many runs a real answer needs* — ~8–9 runs per arm to separate a 20% step gap at CV ~15% (`INFERRED`, same research doc), then the pilot's measured CV. To be measured: the 4-rep variance pilot (AN §4.3).
8. *What we have not proven* + provenance footer.

**Key numbers**

| claim | number | tag | source doc | status |
|---|---|---|---|---|
| thinking per tool call is flat | 3,453 (Q4_K_XL) vs 3,043–3,641 chars | MEASURED, n=1 per arm | 2026-10-31 agentic-thinking-volume-and-levers, Consequences 1 | quotable as pilot; to measure across reps |
| template swap, same server | thinking 304k vs 489k chars (−38%); tool calls 101 vs 156 (−35%) | MEASURED, n=1 | 2026-10-31 redhat-sharp-w208-blind, What the template changed | to measure: 4 reps per arm (AN §4.3 S6.1); 1640 gives steps as 155 → 100 for the same pair, quote one count |
| review quality after the swap | 11/19 vs 9/19 Opus findings | INFERRED (grading) in the source table; C15 tags it MEASURED | same doc, same section | fix first: use the doc's `INFERRED`; "no loss" is n=1, one grader |
| run-to-run noise at identical sampling | steps 100 vs 80 (20%) | MEASURED | 1640, Consequences 2 | quotable; it is the same size as half the template effect |
| k=1 replay cost | 638,197 vs 433,202 total processed tokens (+47%); 8.5% identifiers re-derived | MEASURED, n=1 | 2026-10-31 redhat191-sharpsly2-w208-blind, L69 and Consequences | quotable only with "k=1 arm hit the 3600 s cap, no review written" |
| runs needed per arm | ~8–9 for a 20% step gap at CV ~15% | INFERRED (power estimate) | 2026-10-31 quantization-reasoning-length-compaction-variance, meta takeaway (CANDIDATES §4: fixed in the doc 2026-11-23) | quotable: the takeaway now reads "published agent evaluations use ~5-6 runs, but separating a 20% step difference needs n ≈ 8-9 per arm (INFERRED power estimate)" |
| external replay result | keep-newest 25/32 vs keep-all 22/32; loops 6/64 vs 35/64 | CLAIMED, vendor-internal | 2026-10-31 preserved-thinking-how-much-to-keep §Evidence | quotable as CLAIMED; its k=1 recommendation only with both caveats it now carries (CORRECTED 2026-11-23): k=1 does not prevent Cactus δ 0.5 loops, and our one k=1 run at δ 0 (2026-10-31 redhat191-sharpsly2-w208-blind, the row above) hit the 3600 s cap without completing step A. 1725's bold "never been run" sentence is marked SUPERSEDED: do not quote it |

**Visuals** — committed (fit judged by name, appendix not opened): `campaigns/agentic/2026-10-31-0000-redhat191-sharpsly2-w208-blind/results/charts/agentic_speed.svg` and `agentic_loops.svg` (replay section); the same pair in `…/2026-10-31-0000-redhat191-sharp-w208-blind/` and `…/2026-11-01-0000-redhat191-dp-sharp-w208-blind/`. None shows thinking per call, steps or the template swap (D2 verdict: none). To make: steps × thinking-per-call per arm, with the 4-rep spread, from the new campaign's `results/summary.tsv` via `bench/core/report.py`; whether `report.py` reads the agentic summary is not checked (if not, extend it rather than hand-draw).

**Do not claim** — any causal template or replay effect from n=1 (the noise floor is 20% in steps); "no quality loss" beyond one brief (W2-08), one blind grader; the dp-sharp V2 grade (preliminary, GPU throttled in the 11-01 run); anything for a second brief or another model family; that Q4_K_XL "thinks less" (step effect); that the +47% is a finished-session figure (the run was capped).

**Before writing**
- [ ] Run the S6.1 campaign: sharp vs froggeric, RedHat δ 0, Sly 1.9.1, W2-08 step A, 4 reps per arm via `gen_campaign.py` `kind: agentic` (AN §4.3).
- [ ] The authoritative dp-sharp V2 grade (AN §4.1 row S6.1; TM T18).
- [x] 1635 "~6 runs" vs 8–9 (CAND §4 research); 1725 meta k=1 without the δ 0.5 loops (AN §6.2) (done in the errata pass 2026-11-23: 1635's takeaway says ~5-6 runs is published practice and n ≈ 8-9 per arm is needed for a 20% step gap, `INFERRED`; 1725's meta and Recommendation say k=1 does not prevent δ 0.5 loops and that k=1 at δ 0 has one capped n=1 run, redhat191-sharpsly2-w208-blind; the first version of that correction repeated 1725's stale "never run", fixed after the skeleton review the same day).
- [ ] Fix the stale dp-sharp campaign README ("not run") before citing it (TM L413).
- **Kill outcome:** if the 4-rep pilot puts the template effect inside the run-to-run spread, or thinking per call varies across reps as much as steps do, the thesis falls; the piece then becomes a short "n=1 agentic results do not rank" note inside S1.4.

**Teaser angle:** one file changed, a third of the tool calls gone, and a 20% noise floor that says why we ran it four more times. **Forward link:** S6.3.

---

## S6.2 — What to hand a free local model, and what not to
**Tier:** A · **Sources:** C6, T19 (T20 for the 3-session figure) · **Publishing slot:** #5 · **Size:** long form ~120 lines, teaser ~1,550 chars
**Hook:** Across seven reports at 117k tokens our free local model put 32 of 35 facts on the exact cited line and invented none. Asked for verdicts on four deep reports it scored 8 and 9 of 12, where Haiku scored 12 and 11.
**Thesis:** A free local 35B-A3B worker (Ornith 1.5 on native Radiance) is reliable where a script can check its output and unreliable for judgement, completeness and retyping; its effort setting is inert.

**Outline** (departs from C6: §3 adds the 6-report pass-2 tie beside the 4-report gap, §4 states the manual's prompt rule, §6 adds Haiku's own failure modes)
1. *The rule* — give it work a script can verify; the routing table first.
2. *Where it is trustworthy* — JSON to 131k (1.0 at S/M/L), code inventory to 88k, split with 0 lost lines in 6 of 6, tests 16 of 16 mutants (`MEASURED`, 2026-11-05 ornith-use-cases, Summary); 32/35 facts on the exact line, 0 fabricated, 9/9 planted incidents (`MEASURED`, n=1 per size, 2026-11-04 sly-radiance-ornith-vs-haiku-high-effort, Summary).
3. *Where it is not* — verdicts 8/12 and 9/12 vs Haiku high 12/12 and 11/12 on 4 deep reports; 19 missed incidents in both passes vs 8 → 9; on 6 reports pass 2 tied, 14 vs 14 /18 (`MEASURED`, 2207 Blind quality grading); critical errors ~2 per 6 deep notes, e.g. a reversed sign found only by a later Haiku check (2207; D3 H4); retyping (row below); exhaustive lists, paths, footnoted incidents 0/3 vs Haiku 6/6 (`MEASURED`, 2026-11-06 ornith-manual meta).
4. *Knobs* — effort inert: `low`…`xhigh` and an invalid value gave identical token counts at temp 0; thinking off 26 vs 591 tokens, quality untested (`MEASURED`, ornith-manual, Thinking, effort and sampler). `dp` prompt: −33% tokens, +.02 on `data` (9 tasks); +20% tokens, −.05 on `read` (12 tasks), so `read` keeps Claude Code's prompt alone (`MEASURED`, ornith-manual, System prompt). One document per session: 10/12 vs 7/12 (`MEASURED`, 0814).
5. *Speed and capacity on one card* — decode 219.8 / 205.0 / 174.5 tok/s at 10k/50k/100k; 3 sessions 254 tok/s total vs 174 alone (1.46x); 41–97% of output is reasoning (`MEASURED`, ornith-manual, Speed and capacity). Three depths only, no exponent (rule 16).
6. *Haiku as the complement and as grader* — 21/21 error classes in a 340k log, path recall .969/.941 vs .756/.569; verdict exact on 26/40 notes vs Opus (`MEASURED`, 2026-11-06 haiku-manual). Its traps: effort low broke 30 of 30 FACT lines, effort max wrote nothing (D3 H2, H3). Wall time 1.1–12.7x Ornith's, median 3.9x over 15 pairs (CORRECTED 2026-12-04: 3.66x from the committed rows, not 3.9x), API latency included (`MEASURED`, 0814 Ornith vs Haiku).
7. *What we have not proven* — n=1 per arm mostly; ties below 0.05; arms differ in prompt, tools and effort; no coding-quality score for Ornith 1.5 (S3.2); provenance footer.

**Key numbers**

| claim | number | tag | source doc | status |
|---|---|---|---|---|
| fact extraction at depth | 32 of 35 on the exact line, 0 fabricated, 117k tokens, 7 reports | MEASURED, n=1 per size | 2026-11-04 sly-radiance-ornith-vs-haiku-high-effort, Summary | quotable |
| verdicts, 4 deep reports | Ornith 8/12, 9/12 vs Haiku high 12/12, 11/12 | MEASURED, 2 blind passes | 2207, Blind quality grading | quotable only beside the next row |
| verdicts, 6 deep reports | Ornith 13 → 14 vs Haiku high 16 → 14 /18 (pass 1 → pass 2) | MEASURED, 2 blind passes | 2207, Blind quality grading; Summary caveat "gap shrank from 3 points to 0" | quotable; the hook must not imply a gap on every verdict |
| JSON questions | score 1.0 at S, M, L to 131k; 17 s vs Haiku max 68 s | MEASURED | 2026-11-05 ornith-use-cases, Summary | quotable (C6's "48–89 s" is Ornith's own reasoning arms; name the comparison) |
| retyping a 6k document | one clean run in 480 s, 69k generated tokens, two more cut at 600–720 s; Haiku max 242 s | MEASURED | 0814, Summary table | quotable; the cut runs are not rows (rule 18), name them as cut |
| effort setting inert | identical token counts for low/medium/high/xhigh/invalid at temp 0 | MEASURED | 2026-11-06 ornith-manual, Thinking, effort and sampler | quotable |
| complete error-class list, 340k log | Ornith 16, 16 and 21 of 21 over three runs vs Haiku 21 of 21 | MEASURED | ornith-manual L46; haiku-manual L30 (CORRECTED 2026-11-23: "16, 16 and 21 of 21 (3 runs)") | quotable |

**Visuals** — none committed: no workers campaign has an SVG or a top-level `results.jsonl` (D2 C6, verdict none). The routing table (use / review / avoid, with the evidence cell) is the visual and is prose, not a chart. Optional: one Ornith vs Haiku per-use-case bar pair; no tool emits charts from the workers `summary.jsonl`/ledger (rule 6c, stated) — recommend teaching `bench/core/report.py` or `bench/quality/make_charts.py` that input rather than hand-drawing. PNG export for LinkedIn.

**Do not claim** — a ranking from n=1 arms; that Ornith "matches Haiku on judgement" (4-report gap) or "loses on all verdicts" (6-report tie); speed at depth beyond 100k or as a curve (3 points); anything about Ornith-1.0-35B or about coding quality; Haiku wall times as engine speed (API latency, and Haiku medium ran ~5 h later); that thinking-off is safe (quality untested); capacity "~110k / 7 docs per session" as `MEASURED` (the ~100k session plan is `INFERRED` in T19 and the manual).

**Before writing**
- [x] State the manual's `dp` rule (read profile keeps Claude Code's prompt alone), not 0814's "every profile" (CAND §4 workers; AN §3.6) (done in the errata pass 2026-11-23: 0814 carries a SUPERSEDED note — `dp` is appended on `data` and `code` only, `read` keeps Claude Code's prompt alone; the manual matches the script).
- [x] Ornith's log score as 16, 16 and 21 of 21 (AN §3.6; TM §6 Track A 4) (done in the errata pass 2026-11-23: haiku-manual now reads "16, 16 and 21 of 21 (3 runs)").
- [ ] Say "mostly n=1" and "Ornith 1.5" in the first screen (AN §3.6).
- [ ] Optional, C (S): a 4-depth Radiance run for Ornith 1.5 to give §5 an exponent (TM T19 gaps).

**Teaser angle:** ~~"Free and four times faster on the median task, if a script can check the answer"~~ — CORRECTED 2026-12-04: angle dropped; the median Haiku-to-local time ratio from the committed rows is 3.66, not 3.9 or "four times". The routing rule in one line, the 6-report tie as the caveat, stay. **Forward link:** S6.1 (what drives the token bill), then S6.3.

---

## S6.3 — The stack we would run today
**Tier:** C (closing synthesis; no GPU of its own) · **Sources:** new; inherits S4.3 and S3.2; S2.3, S3.1, S5.2, S5.4, S6.1, S6.2; TM §5 "cost per task" optional · **Publishing slot:** last of all posts (AN §5) · **Size:** long form ~100 lines, teaser ~1,400 chars
**Hook:** Twenty-odd posts on one 32 GB AMD card come down to one table: which engine, which model, which KV, which budget, and which job goes to the free model. Each line carries the result that put it there and the limit that could take it out.
**Thesis:** One decision table (engine, model, KV, budget, worker routing), each line tied to a measured result and its limit, is what the series has earned; lines without a same-day measurement say so.

**Outline**
1. *What "today" means* — the stack line (CLAUDE.md fixpoints: ROCm 10.1, Mesa/RADV 26.2.4, kernel 7.0.0-38, llama.cpp `latest-vulkan` = b11448) and the served set in `stack/llama-swap/models.yaml`, reconciled with what the table recommends.
2. *Engine for a 27B agent* — to be measured: S4.3 (llama.cpp b11448, Sly 1.9.1, native Radiance on Qwen3.8-27B, ≥4 depths, prefix-reuse verdict).
3. *Model* — to be measured: S3.2 TS-TDD on Qwen3.8-27B, Ornith 1.5, Qwen3.5-35B-A3B. History only: July Qwen3.6 / Ornith-1.0-35B scores (S3.1).
4. *KV and context* — quality: no q8_0 KV cost at short context: the Q6 pair is not resolved, and on UD-Q4_K_XL the f16 arm is the further one, +0.0009 [+0.0002, +0.0018], confounded with ctx 32768 / 1 slot (`MEASURED`, 2026-11-09 27b-arms-kld §1); speed: to be measured (S2.3). Capacity: iron rule 13's ~140k f16 bound is an owner bound backed by one `MEASURED` peak (31918 of 32624 MiB at 163840, 2026-07-14 hardest-tasks-27b-vs-35b).
5. *Budget and sampler* — 4x budget at ~133k = +0.3 pts, t=0.37 on the dense 27B; the 35B MoE gains (`MEASURED`, 2026-07-14 hardest-tasks-27b-vs-35b) — Qwen3.6 checkpoints on b9950; the current-model line waits for S3.2's budget axis.
6. *Engine settings that are not optional* — Cactus δ 0 on Sly (0 of 3 briefs at δ 0.5; S5.3/S6.1); `HIP_FORCE_DEV_KERNARG=0` (verified on kernel -34 only, set defensively since 2026-11-17; S5.2); MoE backend `triton_unfused` 16.6 → 110.2 tok/s at 10k, correctness untested (S5.4).
7. *Worker routing* — the S6.2 table; Ornith 1.5 on Radiance 1.16.0 at 219.8 / 205.0 / 174.5 tok/s (3 depths); 3 sessions 1.46x (T20). Agent-harness line (template, replay) from S6.1.
8. *What would change the table* — per line: the result that would move it; optional cost per task (`INFERRED` desk calculation, needs T21 power data); provenance footer.

**Key numbers** (the decision lines and what each waits for)

| claim | number | tag | source doc | status |
|---|---|---|---|---|
| engine for the 27B agent | — | — | S4.3 (arms-speed campaign) | to measure: `campaigns/perf/2026-11-13-1143-27b-arms-speed` |
| model for strict TS coding | — | — | S3.2 | to measure: production-trio TS-TDD (AN §4.3; serving hook for Sly/Radiance is a gap) |
| q8_0 KV vs f16 KV (no q8_0 cost) | q6kf16 − q6k −0.00003 [−0.00031, +0.00031], not resolved; q4kxlf16 − q4kxl +0.0009 [+0.0002, +0.0018], the f16 arm is the further one | MEASURED; "q8_0 not further than f16" INFERRED | 2026-11-09 27b-arms-kld §1 | quotable only with both arms and the confound (the f16 arms ran ctx 32768 / 1 slot), as in S7.2; never as a q8_0 cost; speed line to measure (S2.3) |
| bigger budget at depth, dense 27B | +0.3 pts at 4x, t=0.37 | MEASURED | 2026-07-14 hardest-tasks-27b-vs-35b | quotable as Qwen3.6 history only; current line waits for S3.2 |
| Sly Cactus δ | δ 0.5: 0 of 3 briefs finished, 777 of 1,067 windows looping | MEASURED | 2026-10-30 dpf-brief-fix-heretic-vs-redhat (TM T18) | quotable; δ 0 costs about −29 to −38 % decode on non-loop windows (`INFERRED`, same doc §Summary: 70.4 / 80.1 vs 113.2 tok/s, different content and depth) |
| free worker speed | 219.8 / 205.0 / 174.5 tok/s at 10k/50k/100k; 3 sessions 254 vs 174 (1.46x) | MEASURED | 2026-11-06 ornith-manual, Speed and capacity | quotable with "3 depths, no exponent" |
| MoE backend on Sly | 16.6 → 110.2 tok/s at 10k (6.6x) | MEASURED, means of 3; the 6.6x INFERRED (1702 meta takeaway: 110.2 / 16.6 from rows `dflash-unfused-10000` and `dflash-k7-10000`, reworded 2026-11-23 without a marker) | 2026-11-04 ornith15-radiance-vs-sly-35b-27b | quotable per S5.4's rules; correctness untested (owner decision 2, AN §7) |

**Visuals** — none until the inputs exist (AN §3.6). To make: the decision table itself; optionally S4.3's depth chart reused by path (`bench/core/report.py` output of the arms-speed campaign) and one S3.2 chart (`bench/quality/make_charts.py`). PNG export.

**Do not claim** — any engine line from per-engine numbers taken on different days; any "best coder" line from Qwen3.6 or Ornith-1.0-35B data; speed at depths beyond each line's deepest measured point (rule 16, `INFERRED` with fit range); the served set in `models.yaml` as evidence (it records operator choices, partly `UNMEASURED` per its own comments); a cost-per-task figure as `MEASURED`.

**Before writing**
- [ ] S4.3 results committed (AN §4.3, §5 #10).
- [ ] S3.2 results committed, ≥3 reps (AN §4.3; S3.2's serving-hook gap, AN §4.4).
- [ ] S2.3 KV speed curve, or the KV line states "speed open" (AN §4.3).
- [ ] S6.1 reps for the harness line, or that line says n=1 (AN §4.3).
- [ ] Reconcile `models.yaml` and `docs/guides/vllm/versions.md` with the table (see the result file: no Ornith 1.5 Radiance row in llama-swap; native Radiance row pinned to 1.11.0 "UNMEASURED"; versions.md still marks Sly 1.8.1 "current").
- **Kill outcome:** if S4.3 or S3.2 has not produced committed rows, or produces only n=1, the piece is not published; a table with two empty headline lines is not a closing piece. A depth-dependent engine answer from S4.3 does not kill it — that becomes the line ("llama.cpp below X k, Y above").

**Teaser angle:** the whole programme as one table, with the one line we still would not bet on. **Forward link:** back to S1.1 (the rules every line obeys); no next post.
