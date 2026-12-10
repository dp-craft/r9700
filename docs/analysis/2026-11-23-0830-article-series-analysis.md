# Article series analysis — what to write, in what order, and what each piece still needs

**Date:** 2026-11-23. **Sources:** `docs/articles/TOPIC-MAP.md` (24 topics T01–T24, 2026-11-16), `docs/articles/CANDIDATES.md`
(15 candidates C1–C15, §3 series, §4 errata, §5 parked), the four published articles of 2026-07-16 with their LinkedIn
teasers, and four digests made for this task (timeline of the 82 indexed reports, committed charts per candidate, the
problem catalog by root cause, planned measurements in the private notes). Spot checks in source docs are marked *spot check*.
**Relation to the other files:** `TOPIC-MAP.md` rates what the repo knows per reader question; `CANDIDATES.md` holds the
article plans with their evidence maps. This file groups the articles into seven thematic series, orders them, and says what
blocks each one. It cites candidates and topics by id (C.., T..) and repeats no evidence map. One skeleton file per series
is in this directory (`series-s<n>-<slug>.md`). Writing the skeletons turned up new errata, tool gaps and corrections
to this file (already applied below); they are listed in `2026-11-23-0830-skeleton-pass-findings.md`.

Provenance follows iron rule 1: every number is `MEASURED`, `CLAIMED` or `INFERRED` and carries a doc label (`YYYY-MM-DD slug`),
copied verbatim from TOPIC-MAP, CANDIDATES or a digest. All effort and cost estimates are `INFERRED`. Model names are kept as
each doc uses them: Qwen3.6-27B and Qwen3.8-27B are different checkpoints, and so are Ornith-1.0-35B and Ornith 1.5.
Private plans under `notes/plans/` are named by file only.

**Status 2026-12-10.** Written: S5.4 and S6.2 (version 3), and S4.0, a piece outside the 23 (the 27B engine journey,
outlined in the private `2026-12-01-27b-engine-journey-draft-outline.md`). The three are live on the canonical site
`https://dp-craft.github.io/r9700/` and go to LinkedIn first (private launch plan
`2026-12-01-1257-publishing-and-article-remediation-plan.md` §0). S3.0 is done. The four July articles were never
published live (owner 2026-12-01): where this file calls them published, read "archived in the repository". The §5
order holds for the rest: S1.1 (in draft 2026-12-10, now the method page the launch articles point to), S2.1, S1.2,
S5.2, S3.1, then from slot 8. §7 items 1, 3 and 4 are settled by the launch plan; item 2 (the S5.4 correctness check)
is still open. From 2026-12-10 an article cites the documents it is written from (inline links and a `## Sources`
section).

---

## 1. Summary

Seven series, 23 articles, plus one revision of the four published pieces. Series ids follow the development path of the repo
(2026-07-09 → 2026-11-12); the publishing order in §5 differs. The series: S1 setup and method · S2 llama.cpp speed ·
S3 quality at depth · S4 engines at depth · S5 vLLM and Radiance · S6 local models in practice · S7 fidelity and recall.

| tier | meaning | articles | which |
|---|---|---|---|
| **A** | write now | 13 | S1.1, S1.2 (C4), S1.4, S2.1 (C2), S3.1 (C9), S4.1, S4.2 (C7), S5.2 (C10), S5.3 (C8), S5.4 (C3), S6.2 (C6), S7.1 (C11), S7.2 (C5) |
| **B** | fix docs or errata first | 0 (+ the revision S3.0) | S3.0: the four published articles, not edited (owner decision, §7) |
| **C** | measure first | 9 | S2.2 (C1), S2.3 (C12), S2.4 (C14), S3.2, S4.3, S5.1, S6.1 (C15), S6.3, S7.3 |
| **D** | research or tool work first | 1 | S1.3 (C13) |

**Status after the errata pass (same day, 2026-11-23).** The owner approved the doc-fix round. 29 source docs were
corrected in place with dated markers (`CORRECTED`, `OPEN CONFLICT`, `SUPERSEDED`, `NOTE`), two independent reviews
checked the diff against the docs' tables, committed campaign results and git (125 items; one wrong correction and two
missed ones were found and fixed), and `CANDIDATES.md` §4 now tags each handled entry. The seven articles that were tier B
moved to tier A; the tables below show the old tier as "(was B)". What the pass left open is in §4.2.

**Conclusions for the owner**

1. **Thirteen pieces can be written today with no GPU time.** Six were ready before the errata pass: the Track A picks
   of TOPIC-MAP §6 (C2, C3, C4, C6, C10) and a new opening piece on the setup and the method (S1.1), which every later
   post needs as its link target. Seven became ready with the pass: C5, C7, C8, C9, C11, the hipfire case study (S4.1)
   and the correction log (S1.4).
2. **The four published articles should be corrected before new posts point back at them.** None is still correct as
   printed; one duplicates another (§6.3). The corrections are text edits, and the depth follow-up they promise is C9 (S3.1).
3. **One scaffolded GPU night unblocks the most.** `campaigns/perf/2026-11-13-1143-27b-arms-speed` (plan approved, 0 results)
   would be the first same-day comparison of the three production engines on Qwen3.8-27B. It produces S4.3 and strengthens
   S4.2, S2.1, S5.1, S5.4 and S6.3. A second, 30-minute run (the C1 confirm pair) turns S2.2 into a writable piece.
4. **The errata pass is done.** It handled the nine doc groups that each blocked two or more articles (§6.2), except
   the 1055 Radiance evaluation and the 2026-10-08 build checks. It did not touch the published articles (S3.0) or the
   docs behind tier-C articles.
5. **No "which model codes best" article is possible yet.** Three of the four current models have no TS-TDD score
   (TOPIC-MAP T15). The July quality data is Qwen3.6 and Ornith-1.0 on llama.cpp b9950: usable as history (S3.1), not as a
   recommendation.
6. **Visuals are the weak side.** By chart names, one candidate has ready visuals (C5), seven are partial, seven have none
   (digest `02-haiku-assets.md`). LinkedIn does not render SVG, so every chart also needs a PNG export.
7. **Three problem themes had no candidate** (digest `03-haiku-problems.md`): write-ups that outran the data, build and
   version identity drift, and setup plumbing. The first two become one new article (S1.4); the third is left out (§3.8).
8. **A post needs a readable long form behind it.** The teasers say "link in comments" and the long forms embed charts by
   repo path. The full article lives in `docs/articles/` for now (owner 2026-11-23, §7).

---

## 2. Series overview

| id | slug | reader it serves | arc in one line | articles | ready now (A) |
|---|---|---|---|---|---|
| S1 | `setup-and-method` | anyone who publishes or reads local-model benchmarks | the box, the rules, the instruments that lied, the environment that lied, and what we retracted | 4 | 3 |
| S2 | `llamacpp-speed` | llama.cpp operators, on RDNA4 first | what really sets seconds per turn: cache reuse, host cost, KV precision, backend and build | 4 | 1 |
| S3 | `quality-at-depth` | readers of the July articles; people choosing sampler, budget and model | the shallow "free lunch" re-tested at ~130k, then the model question | 2 (+ S3.0 revision) | 1 |
| S4 | `engines-at-depth` | engine evaluators | one engine evaluated and rejected, the depth lesson it taught, then three engines on one day | 3 | 2 |
| S5 | `vllm-radiance` | vLLM and Radiance operators on AMD | a drafter that pays, a fault that hid behind `/health`, a lossy setting that loops, a default that cost 6.6x | 4 | 3 |
| S6 | `local-in-practice` | agent builders; operators splitting work between local and API | what drives the token bill, what to hand a free worker, and the stack we would run today | 3 | 1 |
| S7 | `fidelity-and-recall` | people choosing a quant or a context size | recall at 131K, distance from Q8_0 per quant, and whether that distance grows with depth | 3 | 2 |

Development path: S1 opens with the box (2026-07-09) and its incidents span every phase; S2 and S3 are the July llama.cpp
work; S4 is September (hipfire, first vLLM contact); S5 runs September to November; S6 is 2026-10-30 to 2026-11-06;
S7 has one doc from 2026-09-02 and the KLD work of 2026-11-09 to 11-12 (phases per digest `01-haiku-timeline.md`).

---

## 3. The series in development-path order

Tiers are defined in §4. *Visuals* quotes the name-based verdict of digest `02-haiku-assets.md` (no SVG was opened there).
Sizes: S ≤ half a day, M ≈ 1–2 days, L > 2 days (`INFERRED`).

**Numbers inside titles and theses** are the candidates' hooks. Their tags: 29% = 161.1 → 115.1 tok/s, −28.6% (`MEASURED`,
b9950, 2026-07-16 mtp-sampler-tax) · 6.6x = 16.6 → 110.2 tok/s at 10k, and the fallen "200 tok/s" verdict = 219.8 tok/s
(`MEASURED`, 2026-11-04 ornith15-radiance-vs-sly-35b-27b) · 4x budget at ~133k = +0.3 pts, t=0.37 (`MEASURED`, 2026-07-14
hardest-tasks-27b-vs-35b) · MRCR at 131K = 0.8500, n=35, CI ±0.113 (`MEASURED`, 2026-09-02 mrcr-v2-qwen38-27b-q6k; the
frontier scores it is compared with are `CLAIMED`) · bit 44 = `INFERRED`, strong, from one `MEASURED` pointer log (2026-10-23
vllm-gpu-fault-solved-hip-kernarg) · "160k" in C7's title is a projection (`INFERRED`, 2026-09-10 hipfire-final-analysis).

### 3.1 S1 — `setup-and-method`

**Arc.** The reader first learns what the machine is and how a number earns a tag (S1.1), then sees six cases where the
instrument was wrong (S1.2), then the cases where the card was not ours (S1.3), and last the cases where instrument and card
were fine and our own write-up was wrong (S1.4). After the series the reader can judge every other post.

| id | working title | thesis | sources | tier | missing | visuals |
|---|---|---|---|---|---|---|
| S1.1 | One 32 GB AMD card and the rules we measure by | A benchmark number is only usable with its versions, its provenance tag and its depth; this is the box, the stack, and the rules each incident left behind | new; T22, T03, CLAUDE.md fixpoints and iron rules 14–18 | A | nothing measured; quote one doc-backed row per rule and no CLAUDE.md-only incident; refresh `docs/guides/GUIDE.md` version pins if the piece links to it | none; one stack diagram and one table are enough |
| S1.2 | When the ruler is broken | Most wrong conclusions came from the instrument, not the model; each has a cheap guard | C4, T22 | A | fix-first items done 2026-11-23: the maxctx-f16 banner now says unsampled, the runner doc's nine errata are corrected | partial: `d9_correction`, `fluctuation` exist; no chart for the cache, flag or formula cases |
| S1.3 | The GPU is not yours | On a desktop-shared card the dangerous failures are silent; gate on free VRAM before booting | C13, T23 | D | a findings note for the incidents that exist only as CLAUDE.md prose (§4.4) | none |
| S1.4 | What we retracted: a correction log | When instrument and card were fine, the write-up still failed: a verdict that disagreed with its table, a ratio of the wrong quantity, one build under three names | new; digest 01 §2, digest 03 themes I and G, CANDIDATES §4 | A (was B) | nothing: the errata pass ran 2026-11-23; its fix log is the tagged CANDIDATES §4 list plus the dated markers in the reports | none; the turning-point table is the visual |

**Why the two new ones.** S1.1: the four published articles each repeat the setup, and their stack line is now stale
(§6.3); one opener resets it and gives every teaser a link target. S1.4: digest 03 finds 99 catalog rows (63 from our own
docs) under "write-ups that outran the data" and no candidate for them; digest 01 lists 15 turning points where a later
result overturned an earlier one (11 stated in the docs, 4 the digest's own reading). The published
*assumptions-vs-reality* is the precedent for the genre.

### 3.2 S2 — `llamacpp-speed`

**Arc.** July's sweep crowned Vulkan + MTP. The next four months qualified it: "slow prefill" was a small-prompt artifact
and prefix reuse decides latency (S2.1); a sampler setting that changes no token costs decode (S2.2); the q8_0 KV verdict
moved with the build (S2.3); the backend answer is not stable across builds (S2.4). Order: settled findings first, moving
ones last.

| id | working title | thesis | sources | tier | missing | visuals |
|---|---|---|---|---|---|---|
| S2.1 | Prefix reuse, not raw prefill, decides agentic latency | A cold prefill at agentic depth measures a request that rarely occurs; with a warm prefix a 32K turn costs seconds | C2, T08 | A | MRCR ratio fixed in the doc 2026-11-23 (~12–14x, `INFERRED`, with the cold-load split); writing rules: quote only 1055's prefix rows and no warm-TTFT winner; say the changed tail was ~25 tokens | partial: `conv_ttft`, `conv_prefill_new` (vLLM); no chart for the llama.cpp cold-vs-warm headline |
| S2.2 | A sampler setting that changes no tokens still costs 29% of decode | Any penalty sampler adds a fixed host cost per token, which hurts most on the fastest step | C1, T04 | C (small) | one confirm pair on b11448 (§4.3) | none |
| S2.3 | q8_0 KV: free in quality, not in speed, and the answer moved with the build | The quality cost is unresolved; the July prefill penalty may be gone | C12, T05 | C | an f16 vs q8_0 curve on b11448 at ≥4 depths (§4.3); the detailed doc's §8 vs §9 conflict | partial: `d5_kv_by_task`; no speed chart |
| S2.4 | Vulkan or ROCm on RDNA4? It depends on model, build and depth | There is no stable backend answer; pin the build in every number | C14, T02, T01, T03, T13 | C (L) | a same-commit Vulkan vs ROCm curve, dense and MoE (§4.3); build-label errata; the 2026-10-08 build-check contradiction; C14's stew675 hook compares arms with different stock base commits (skeleton-pass findings §2) | partial: muse-glimmer depth pair (build-confounded) |

The published *27b-coding-model-on-one-amd-card* is this series' historical opener (MTP as the largest decode lever); see §6.3.

### 3.3 S3 — `quality-at-depth`

**Arc.** The four published pieces said "cap the thinking budget, it is free" on 50–100-token prompts and named depth as
the open gap. S3.1 closes the gap for the July models. S3.2 asks the question readers actually have — which model — and
cannot be written until the current models are scored.

| id | working title | thesis | sources | tier | missing | visuals |
|---|---|---|---|---|---|---|
| S3.0 | (revision) the four published articles | Dated correction notes, not new posts | published ×4; CANDIDATES §4 "docs/articles" | B | the edits in §6.3; owner decision on archiving one (§7) | existing `reasoning_budget_sweep` |
| S3.1 | The free lunch at 128k: what survives at depth | At ~133k a 4x budget buys nothing on the dense 27B, matters on the 35B MoE; the vendor coding sampler wins; the wall is lint and types | C9, T16, T15 | A (was B) | errata fixed 2026-11-23; writing rules: cite hardest-tasks for the numbers (the recommendation doc's meta `campaign:` line now names that campaign, CORRECTED 2026-11-23); say the 1024 cap is shallow-only; do not quote MTP acceptance under presence_penalty 1.5 (open conflict noted in the doc) | partial: budget-by-depth, quant ladder, rerun charts; none for 4096 → 16384 |
| S3.2 | Which local coder? The served models on strict TypeScript | A model comparison needs the models that are actually served, the same suite, and ≥3 reps | new; T15, T16 | C (L) | TS-TDD on Qwen3.8-27B, Ornith 1.5 and Qwen3.5-35B-A3B (§4.3) | none until run; the quality chart tools then apply |

**Why S3.2.** T15 is the question with the widest audience and the largest hole: only Qwen3.6-35B-A3B of the four current
models has a score. The July comparison (Ornith-1.0-35B vs Qwen3.6-35B-A3B, Gemma at n=1) becomes its history section, not
a standalone piece.

### 3.4 S4 — `engines-at-depth`

**Arc.** September's first alternative engine decoded 81% faster on a short prompt with a 512-token cap, 120.00 vs
66.32 tok/s (`MEASURED`, 2026-09-10 hipfire-bench-rocm713-final), and lost on prefill at depth; the same evaluation has
llama.cpp + MTP ahead on decode at 18k–73k (`MEASURED`, 2026-09-10 hipfire-final-analysis §3.3) (S4.1). That evaluation is where the depth rule came from; S4.2 generalises it across three engine pairs. S4.3 applies the
rule to the stacks in use today.

| id | working title | thesis | sources | tier | missing | visuals |
|---|---|---|---|---|---|---|
| S4.1 | Evaluating a new engine: hipfire 0.3.0-beta on RDNA4 | A short-context win, a prefill cliff that was a dispatcher threshold, a cache that is zero under two agents, and faults behind a healthy `/health` | new; T10, C7 §2, digest 03 stories A1, B2, C1, E1, E4, E5 | A (was B) | errata resolved 2026-11-23 (the 1.4x verdict stands: both ratios are against DFlash off, the table's 1.7x is against DFlash on; ROCm 7.13 is right for that doc; baseline labels fixed); still: owner decision on publishing a critical piece about a beta (§7) | none |
| S4.2 | Depth is a variable: engine rankings that flip with context depth (C7's "8k to 160k" dropped: no flip is measured beyond 98k) | Prefill decays as a power law with an engine-specific exponent; a single-depth comparison picks the wrong engine | C7, T07 | A (was B) | rocm713 and 0900 errata handled 2026-11-23; writing rules: state that the DFlash2 depth trend follows the no-spec baseline; quote 1055's workload rows only (1055 was not part of the pass); better after S4.3's data | partial: depth charts in 12 vLLM campaigns; none for the hipfire flip (the hook) |
| S4.3 | Three engines, one model, one day: llama.cpp, Sly and Radiance on Qwen3.8-27B | The comparison the repo has never had: same model, same day, ≥4 depths, with a prefix-reuse verdict per engine | new; T07, T08, T09, T20 | C | run the scaffolded arms-speed campaign (§4.3) | none until run; `bench/core/report.py` then applies |

**Why S4.1 and S4.3.** S4.1: four hipfire docs hold more than C7 §2 can carry (TOPIC-MAP T10 suggests a short "why we did
not adopt" note); it is pinned to 0.3.0-beta and must say so. S4.3: TOPIC-MAP T07 calls it "the comparison that matters
now"; C7 can be written from September data, but the current scoreboard is a different article.

### 3.5 S5 — `vllm-radiance`

**Arc.** In development order: the vLLM fork track became worth the effort when a separate drafter lifted 27B decode
from 33.8 to 136.6 tok/s at 8k (`MEASURED`, 2026-10-22 vllm-sly-mxfp4-dflash) (S5.1); the same runs hit a random GPU
fault that `/health` never reported (S5.2); a default acceptance setting made agents loop (S5.3); and a default MoE
backend held a 35B-A3B far below its reachable decode rate (S5.4). The reader learns which defaults to distrust on AMD.

| id | working title | thesis | sources | tier | missing | visuals |
|---|---|---|---|---|---|---|
| S5.1 | A drafter against the model's own MTP head: DFlash2 on a 27B | A small drafter multiplies decode at every measured depth and beats the built-in MTP head at δ 0, at a known cost in cache alignment and KV pool | new; T09, C7 §5a, C8 §1, C5 §5 | C (small) | reconcile the three 10k decode figures for the 27B on Sly (§6.2), by a rerun or by the arms-speed data | partial: `depth_decode`, `depth_prefill`, `conv_*` in the 1406 and 2232 campaigns |
| S5.2 | A random GPU memory fault, a cleared bit 44, and one environment variable | An investigation narrative: suspects that fell, a pointer log, a fix proven on one kernel only | C10, T12 | A | the three cross-notes (1745, 1506, 0023) and the drop date are done 2026-11-23 (decided 2026-10-24, first committed 2026-10-25; both guides now say so); say "verified on kernel -34 only, set again defensively since 2026-11-17" | none; a timeline diagram |
| S5.3 | Faster per token, slower per task: lossy acceptance traps an agent in loops | Relaxed speculative acceptance raises tok/s and raises wall time and tokens per task | C8, T11 | A (was B) | 0900 and 1725 fixed 2026-11-23 (the 10k decode figures are within request-to-request spread at this n; 1725's meta now carries the δ 0.5 loops); still: present as a case study with quality open (n=1 per arm) | partial: `agentic_speed`, `agentic_loops` (1.9.1 run); none for the 1.8.1 incident |
| S5.4 | One flag, 6.6x: where vLLM's MoE decode gap came from | The default EMULATION MoE backend, not the GPU, held a 35B-A3B back; our own "no 35B reaches 200 tok/s" verdict then fell | C3, T09 | A | meta tags and labels in 1630, 1702 and 1746 fixed 2026-11-23; writing rules: one source per number; drop the quarantined ROCM_ATTN row; no single 27B reference number; state that correctness of `triton_unfused` is untested, or run the short check first (§7) | none; the flag A/B has no chart |

**Why S5.1.** Without it the series is four traps and no reason to run the fork. Its numbers exist at three Sly versions
with committed depth charts, and the KLD doc adds a quality side (no resolved DFlash cost, C5 §5). CANDIDATES §3 orders
this series C3 → C10 → C8 by hook strength; the development order above is the reverse.

### 3.6 S6 — `local-in-practice`

**Arc.** Real Claude Code review sessions on a local 27B showed that steps and templates, not thinking density, set the
token bill (S6.1). The worker campaigns then showed which jobs a free local model does reliably and which it does not
(S6.2). S6.3 closes the whole programme: the configuration we would run today and the evidence behind each line.

| id | working title | thesis | sources | tier | missing | visuals |
|---|---|---|---|---|---|---|
| S6.1 | Agentic token cost is set by steps and templates, not thinking density | Thinking per tool call is flat; step count, chat template and replay policy drive the bill | C15, T18 | C (L) | repeated runs per arm on one template pair (§4.3); the authoritative dp-sharp V2 grade | none |
| S6.2 | What to hand a free local model, and what not to | A local 35B-A3B worker is reliable where a script can check the output and not for judgement, completeness or retyping | C6, T19 | A | done 2026-11-23: the dp-prompt rule (the manual is right; 0814 carries a superseded note) and the 16, 16 and 21 of 21 wording; writing rules: say "mostly n=1" and "Ornith 1.5"; quote the 6-report tie beside the 4-report gap | none; the routing table is the visual |
| S6.3 | The stack we would run today | One decision table: engine, model, KV, budget and worker routing, each line tied to a measured result and its limit | new; all series | C | S4.3 and S3.2 results; optional cost-per-task desk calculation (TOPIC-MAP §5) | none until its inputs exist |

**Why S6.3.** A series set needs a closing piece that a reader can act on. Written today it would rest on per-engine
numbers from different days and on quality scores of superseded checkpoints, so it waits for S4.3 and S3.2.

### 3.7 S7 — `fidelity-and-recall`

**Arc.** What long context and quantization cost, measured directly: recall on the deepest MRCR bucket (S7.1), distance
from a Q8_0 reference per quant and engine (S7.2), and whether that distance grows with depth or depends on content (S7.3).

| id | working title | thesis | sources | tier | missing | visuals |
|---|---|---|---|---|---|---|
| S7.1 | MRCR v2 at 131K on one 32 GB card | A local 27B Q6_K scores in the published frontier band on the hardest bucket; failures are wrong-instance picks | C11, T17 | A (was B) | MRCR errata fixed 2026-11-23 (acceptance figures labelled, speedup ~12–14x with the cold-load split, Gemma and Q6 wording); still: the leaderboard rows are `CLAIMED` from aggregator sites | none; the committed CSV could be charted (`INFERRED`, digest 02) |
| S7.2 | Quant fidelity on one card: Q6_K, IQ4R, and MXFP4 on both serving engines (C5's "every engine" dropped: MXFP4 ran on Radiance and Sly only) | The 4-bit format, not the engine, sets the distance; q8_0 KV and DFlash show no resolved cost, an int4 LM head does | C5, T14 | A (was B) | KLD count and label errata fixed 2026-11-23; writing rules: frame KL as closeness, not task quality; hold the IQ4R vs Q4_K_XL ranking sentence until the per-stratum re-score (§4.2); do not quote the two open conflicts noted in the doc (78/128 vs 77/87, IQ6R boot) | ready: `kld-scorecard`, `kld-effects`, `kld-typical-vs-mean` |
| S7.3 | Does quant cost grow with context? | Every KL number so far is short-context | new; T14, T05, TOPIC-MAP §5 "KL at depth" | C (L) | long-prompt KL and a stratified prompt set (§4.3) | none until run; `bench/perf/kld_charts.py` then applies |

### 3.8 Left out, and why

- **T01 as a standalone tuning piece** — the sweep is Qwen3.6 on b9950; a re-sweep on b11448 belongs in the S2.4 campaign and becomes its how-to section.
- **T03 build checks** — bookkeeping (TOPIC-MAP: "no standalone piece"); feeds S2.4 and S1.3.
- **T20 concurrency ("how many agents per card")** — every point is a different model, engine and depth; the n=2 cells of S4.3 are the first grid. A section of S4.3 until then.
- **T21 power and tokens per joule** — 11 docs touch power, none studies it; needs a power-cap sweep that no plan covers. Returns as an article once run.
- **T24 fine-tuning** — all `CLAIMED`, no training run on this box (parked in CANDIDATES §5).
- **T06 "sizing a context window" how-to** — needs the measured-capacity table and gemma4 support in `gguf_kv.py` (both D, S); until then a section of S1.2 (formula error) and S2.3.
- **T13 driver upgrade how-to** — its hook is `CLAIMED` from an off-repo log; a sidebar of S2.4 once the log is committed.
- **"Can a local 27B review code?"** — n=1 per arm and one blind-graded brief; stays a section of S6.1.
- **Setup and plumbing incidents** (digest 03 theme J: root disk filled by image pulls, `pkill -f` killing its own shell, an installer exiting 0 on failure) — true and useful, but no measurement and a narrow audience; two or three become a sidebar of S1.3.
- **KL method-only piece** — its core (noise floors, the scorer bug) is already S1.2 §2 and S7.2 §2 and §6.
- **Qwen3.6-27B vs Qwen3.8-27B "what changed"** — one side-by-side row with disputed labels (TOPIC-MAP §5); needs its own measurement, no plan.

---

## 4. Readiness matrix

### 4.1 Tiers

- **A — write now.** Every number the piece quotes is tagged and from a named doc; open errata touch wording or are avoided by quoting one named source ("fix first", ≤1 h each).
- **B — fix docs or errata first, then write.** An open erratum changes a number, verdict or tag the piece would quote.
- **C — measure first.** The headline rests on one depth, n=1, a build four or more releases old, or was never measured (iron rules 2, 16, 17, 18).
- **D — research or tool work first.** A tool cannot do the job, or the evidence exists only as prose with no findings doc.

These are the four tracks of TOPIC-MAP §1. All effort figures below are `INFERRED`.

| id | tier | blocker in one line | work to unblock | GPU | writing |
|---|---|---|---|---|---|
| S1.1 | A | none | — | 0 | M |
| S1.2 | A | none (fix-first items done 2026-11-23) | — | 0 | M |
| S2.1 | A | none (MRCR ratio fixed 2026-11-23; two writing rules) | — | 0 | S |
| S5.2 | A | none (cross-notes and date done 2026-11-23) | — | 0 | M |
| S5.4 | A | correctness caveat (meta tags fixed 2026-11-23) | optional check S | 0 (optional S) | M |
| S6.2 | A | none (both wordings done 2026-11-23) | — | 0 | M |
| S3.1 | A (was B) | none (errata handled 2026-11-23) | — | 0 | M |
| S7.2 | A (was B) | none (errata handled 2026-11-23); the ranking sentence waits for the re-score | — | 0 | M |
| S7.1 | A (was B) | none (errata handled 2026-11-23) | — | 0 | S |
| S4.2 | A (was B) | none (errata handled 2026-11-23); quoting rules stay | — | 0 | M |
| S4.1 | A (was B) | owner decision only (errata handled 2026-11-23) | — | 0 | S–M |
| S5.3 | A (was B) | none (errata handled 2026-11-23); quality framed as open | — | 0 (C upgrade: M) | M |
| S1.4 | A (was B) | none (the pass ran 2026-11-23) | — | 0 | M |
| S3.0 | B | edits to the four published files and their teasers (edit list in `series-s3-quality-at-depth.md`) | 2–3 h | 0 | — |
| S2.2 | C | confirm pair on b11448 | S | ~30 min (CANDIDATES C1) | S |
| S4.3 | C | arms-speed campaign | launch only; scaffolded | ~7–8 h minimal tier (its README) | M |
| S5.1 | C | 27B Sly decode reconciliation | S, or free with S4.3 | 1–2 h | M |
| S2.3 | C | KV curve | S design | ~3–4 h (TOPIC-MAP §6) | M |
| S2.4 | C | same-commit backend curve; ROCm `-fa on` fault in the way | M design, T12 test first | several nights | L |
| S3.2 | C | production-trio TS-TDD | M design; engine hook | ~2 nights (TOPIC-MAP §6) | M |
| S6.1 | C | repeated agentic runs; V2 grade | M design | L | M |
| S7.3 | C | long-prompt KL; stratified set | L; tool work first | L | M |
| S6.3 | C | inherits S4.3 and S3.2 | — | 0 of its own | M |
| S1.3 | D | findings note for prose-only incidents | S | 0 | M |

### 4.2 Tier B — the errata per article

**Status 2026-11-23:** the errata below were handled in the source docs the same day; CANDIDATES §4 tags each entry.
The list is kept as the record of what blocked each article. Still open after the pass:

- **Owner decisions, taken 2026-11-23:** S3.0, the four published articles, gets done in a new session. Two were settled the same day in the docs: the recommendation doc's meta `campaign:` line now names the 2026-07-14-0000 campaign (its four config labels exist only there), and the hardest-tasks Recommended config now sets the 35B at budget 16384, with the speed ratios restated for that budget.
- **Needs a measurement:** MTP acceptance under presence_penalty 1.5, 83 → 66 vs 81.5 → 77.4 (both `MEASURED`, different conditions; a pp 0 vs pp 1.5 rerun with more seeds settles it); the 27B Sly DFlash2 decode at 10k, where 100.2 vs 86.9 is within request-to-request spread at n=2–3 (a rerun at fixed δ, ctx, temperature and statistic settles it).
- **No committed data:** KLD 78/128 vs 77/87; IQ6R single-card boot vs the card's `--tp 2`.
- **Not part of the pass:** the 1055 Radiance evaluation (eleven internal conflicts; articles quote its named rows only), the 2026-10-08 build checks and the other docs behind tier-C articles, `GUIDE.md` and the driver runbook pins.
- **Precondition unchanged:** the per-stratum KLD re-score before the IQ4R vs Q4_K_XL ranking sentence (S7.2).

Ids are the doc groups of CANDIDATES §4 (L752–867); wording is quoted from there. The figures below are the conflicting
statements as they stood before the pass, each from the doc named beside it; none is endorsed here.

- **S3.0** — "docs/articles" group, plus two items found for this file (§6.3).
- **S3.1 (C9)** — `…27b-quality-at-depth-recommendation.md`: meta cites the wrong campaign; "2.6–3.7x faster to a full answer" is the decode ratio; "best-of-3 35B < one Q6_K reply" fails at rb16384; the 35B −4.3 read as a benefit. `…hardest-tasks-27b-vs-35b.md`: speed 2.6–3.7x vs 2.6x/3.5x; Axis 2 cross-model deltas; the "~3 orders of magnitude" KLD remark. `…quality-at-depth-detailed.md`: §8 vs §9 on q8_0 at 128k. Pre-summary: rerun gain attributed to the wrong model.
- **S7.2 (C5)** — `2026-11-09-1825-27b-arms-kld.md`: "fifteen arms" vs 12 + 3 floors; 78/128 vs 77/87; IQ6R boot vs `--tp 2`; 6–9 GiB vs 40–52%; q6k boot peak below the at-ready figure. Also: `notes/plans/2026-11-13-1220-27b-kld-next-tests-plan.md` contains a no-GPU re-score step that the plan names as a precondition for publishing per-kind numbers; run or consciously skip it before the ranking sentence is final.
- **S7.1 (C11)** — `2026-09-02-1437-mrcr-v2-qwen38-27b-q6k.md`: 54.3% (setup check) vs 94% (run) MTP acceptance; 12.5x vs ~13.9x; the Gemma row's subset issue; the Q6 retrieval conclusion; Qwen3.8 naming.
- **S4.2 (C7)** and **S4.1** — `…hipfire-bench-rocm713-final.md`: verdict 1.4x vs table 1.7x, header ROCm 7.13 vs final-analysis ROCm 10.0; `…hipfire-bench-baseline.md`: headline table swaps the two 27B models; `…0900-vllm-redhat-mxfp4-depth-transposed.md`: "no exponent quoted" yet quotes −0.068; 1055: quote only the listed rows.
- **S5.3 (C8)** — 0900: 10k DFlash2 decode 122.3 vs 86.9 unreconciled; `…1725-preserved-thinking…`: meta recommends k=1 without the δ 0.5 loops its body reports. Upgrade to a result (tier C): a second δ 0.5 repetition on Sly 1.9.1, same brief, via `gen_campaign.py` `kind: agentic` (TOPIC-MAP T11).
- **S1.4** — all of the above; it is written from the fix log.

### 4.3 Tier C — the measurements

Every campaign is scaffolded with **`/benchmark-new-campaign`** and written up with **`/benchmark-results`** (memory column
mandatory); `stack/gpu/gpu_exclusive.sh` runs before any boot. Parameters are the ones TOPIC-MAP proposes.

| article | what to run | engine / model | owning tool | plan in the private notes |
|---|---|---|---|---|
| S2.2 | one `presence_penalty` 0 vs 0.01 pair, MTP on, byte-identical reply check | llama.cpp Vulkan b11448; the 35B-A3B of the original pair (model choice `INFERRED`; TOPIC-MAP names none) | `serve_llamacpp.sh` + `capture_engine.py probe` via `bench/perf/engine-bench/run.sh` (check first that the probe can set `presence_penalty` and record the reply hash and draft counts; the July run was hand-driven); or the recipe of `campaigns/perf/2026-07-16-0927-mtp-sampler-tax` if it still runs (not checked) | none |
| S4.3 | cold ladder 8k/32k/100k/200k reps 3, n=2 cells, growing conversation to ~205k (its README) | llama.cpp b11448, Sly 1.11.0-rocm10.1 (arms `d`, `d0`), native Radiance 1.17.0 (arm `a`: 1.11.0), as the campaign's `spec.json` pins them; TOPIC-MAP T07 says Sly 1.9.1. Qwen3.8-27B, a different quant and format per engine, llama.cpp arms on q8_0 KV | the existing `campaigns/perf/2026-11-13-1143-27b-arms-speed/run.sh`; charts by `bench/core/report.py` | `2026-11-12-1200-27b-arms-speed-campaign-plan.md` (approved) |
| S5.1 | 27B on Sly 1.9.1 at ctx 110000 and 262000, δ 0 and 0.5, ≥4 depths | Sly 1.9.1; RedHat Qwen3.8-27B MXFP4 + DFlash2 | `serve_vllm.sh` profiles + `bench/perf/engine-bench/run.sh`; check first whether the arms-speed arms already cover it | none of its own |
| S2.3 | f16 vs q8_0, depths 8k/32k/64k/128k/160k, reps 3, MTP on, prefill and decode exponents | llama.cpp Vulkan b11448; Qwen3.8-27B UD-Q4_K_XL | `gen_campaign.py` throughput kind; `sweep.py` holds the KV ≤5% rule | none for speed; the KLD plan above covers KV quality at depth |
| S2.4 | b11448 Vulkan vs b11448 ROCm (stock) vs stew675 ROCm, 8k/32k/64k/128k, reps 3; a `sweep.py` re-sweep can share the nights | llama.cpp; Qwen3.8-27B Q4_K_XL (dense) and Qwen3.6-35B-A3B (MoE) | `gen_campaign.py` throughput kind; builds by `/llamacpp-build`. Precondition: the ROCm `-fa on` fault (T12 kernarg test: an `investigation` campaign, 10 boots per arm) | none |
| S3.2 | 5 tasks × 3 reps at ~120k, budget 4096 vs 16384, temp per model card; 2 more Gemma reps | Qwen3.8-27B (llama.cpp b11448), Ornith 1.5 (Radiance), Qwen3.5-35B-A3B (Sly `triton_unfused`) | `bench/quality/run_capture.sh` (the stated hand-written TS exception of iron rule 6). It serves only through `serve_llamacpp.sh` (L44, L213), so the Radiance and Sly arms need a serving hook first: a tool change | the KLD plan holds a TS-TDD pilot; `2026-07-15-pricing-deferred-task-design.md` adds one task |
| S6.1 | sharp vs froggeric template, RedHat δ 0, W2-08 step A, 4 reps per arm as a variance pilot (8–9 to resolve a 20% step gap, `INFERRED`, 2026-10-31 quantization-reasoning-length-compaction-variance) | Sly 1.9.1; RedHat Qwen3.8-27B MXFP4 | `gen_campaign.py` `kind: agentic` | none |
| S7.3 | KL at 32k/64k/100k positions on a prompt subset; per-stratum scoring | llama.cpp, Radiance, Sly; Qwen3.8-27B arms | the KLD tooling of `campaigns/perf/2026-11-09-1825-27b-arms-kld`, charts by `bench/perf/kld_charts.py`; long-prompt support is a tool gap (TOPIC-MAP §5) | `2026-11-13-1220-27b-kld-next-tests-plan.md` (approved, not started) |

### 4.4 Tier D

- **S1.3 (C13).** CANDIDATES lists four incidents that exist only as CLAUDE.md prose: the 2026-07-15 orphaned `llama-server`, the 2026-07-15 interrupted reply graded as real, the 2026-09-10 hipfire residency, the 2026-09-10 `/unload` POST 405. Needed: one findings note under `docs/findings/` that cites the discarded rows or CSVs, if they still exist. No tool emits such a note (iron rule 6c: stated here); it is a hand-written findings doc with a meta block. One anchor already exists: 2026-09-10 hipfire-final-analysis §5.3 records an invalidated result with llama-swap holding 30 343 of 32 624 MB (`MEASURED` per that doc, no row cited; *spot check*). Whether that is the incident of iron rule 15 is unsettled (§6.5).
- **Tool gaps that touch other tiers** (recommendations only, iron rule 9): a serving hook for non-llama.cpp engines in `run_capture.sh` (S3.2); long-prompt support in the KLD tool (S7.3); a histogram for `bench/quality/mrcr/` results (S7.1 visual); `compare_builds.py` refusing PROMOTE without the 32768 shape (TOPIC-MAP T03; S2.4).

---

## 5. Recommended publishing order

Rule: the first posts are tier A, the first one establishes the setup and the method, each stands alone, and each names
the next. Doc fixes and GPU nights run beside the writing.

| # | article | tier today | why here | links forward to |
|---|---|---|---|---|
| 1 | S1.1 setup and method | A | the link target for every later post; resets the stale stack line of the July pieces | S2.1, S1.2 |
| 2 | S2.1 prefix reuse (C2) | A | the most transferable lesson; no GPU; TOPIC-MAP's first pick | S4.3, S2.2 |
| 3 | S1.2 when the ruler is broken (C4) | A | puts the method on record before the result posts | S1.3, S7.2 |
| 4 | S5.4 one flag, 6.6x (C3) | A | strongest single number of the fork track | S5.2, S6.2 |
| 5 | S6.2 local worker vs Haiku (C6) | A | the practical piece; widest non-specialist audience | S6.1, S6.3 |
| 6 | S5.2 the bit-44 fault (C10) | A | narrative; shows the method under pressure | S5.3 |
| 7 | S3.1 the free lunch at 128k (C9), with S3.0 | A since 2026-11-23 (S3.0 edits still to do) | the follow-up the July posts promised; carries their corrections | S3.2 |
| 8 | S2.2 sampler tax (C1) | C → A after the pair | strong hook, 30 minutes of GPU; move up as soon as the pair is in `results/` | S2.3 |
| 9 | S7.2 quant fidelity (C5) | A since 2026-11-23 | best-instrumented result; the only one with ready charts | S7.1, S7.3 |
| 10 | S4.3 three engines, or S4.2 (C7) if the campaign has not run | C / A | the current scoreboard, with C7 as its method companion | S6.3 |

After these: S5.3, S7.1, S1.3, S5.1, S4.1, S1.4, S2.3, S2.4, S3.2, S6.1, S7.3, and S6.3 last.

**Work queue beside the writing.** GPU night 1: the C1 confirm pair, then the arms-speed campaign (TOPIC-MAP's "overall
first pick"). Night 2: the KV curve (S2.3). Then the production-trio TS-TDD (S3.2). Desk: S3.0 edits before post 7 (the C9
and KLD errata are done); the incident note (S1.3) at any time.

**Differences from CANDIDATES §3** (C2 → C1 → C3 → C4 → C6 → C10 → C5 → C9 → C7 → …):
1. S1.1 is inserted first. CANDIDATES has no opener; the July pieces each carried their own setup paragraph.
2. C4 moves from fourth to third, ahead of C3, so the method is on record before the first vLLM result.
3. C1 moves from second to eighth by default. It is tier C until the b11448 pair exists; it returns to slot 3 or 4 the day the pair is committed.
4. C9 moves ahead of C5. It closes a promise made in four published posts and carries their corrections.
5. C7 yields to S4.3 if the arms-speed data exists by then; CANDIDATES already calls C7 "better after the arms-speed campaign".

---

## 6. Cross-cutting requirements for factual quality

### 6.1 What every article carries

- **A stack line**: GPU and override, ROCm, kernel, Mesa, engine build or image tag, model with checkpoint and quant, ctx, `-ub`/`-b`/`-fa`, KV type, and the power cap if one was set (iron rule 2; TOPIC-MAP T21 names unrecorded power state as a confound).
- **A provenance tag and a doc label on every number**, one source per number. Ratios computed for the article are `INFERRED` and say from which rows.
- **n and reps beside every comparison.** n=1 results are case studies, not rankings.
- **A depth curve wherever engines are compared**: ≥4 depths, log-log fit, exponent and R² beside the rates, the fit range stated, anything beyond the deepest point tagged `INFERRED` (iron rule 16). A cold-prefill number is labelled as cold; agentic claims use a growing conversation (iron rule 17).
- **Memory as sampled** (`vram_sampler.py`), never calculated (iron rule 7). **No interrupted row** in a table (iron rule 18).
- **Checkpoint names as the source doc uses them.** Qwen3.6-27B (July quality work) is not Qwen3.8-27B (September onward); Ornith-1.0-35B (GGUF, llama.cpp, July) is not Ornith 1.5 (native Radiance, November); Qwen3.5-35B-A3B and Qwen3.6-35B-A3B are distinct.
- **A "what we have not proven" section**, as in the published four, and a provenance footer.
- **Format precedent** (published four): long form 101–126 lines; teaser 19–22 lines, about 1,400–1,600 characters, hook first, one caveat paragraph, "link in comments", 5–6 hashtags; one hero chart, exported to PNG for LinkedIn.

### 6.2 Errata that block more than one article

**Status 2026-11-23:** every doc in this table except 1055 and the 2026-10-08 build checks was handled in the errata
pass (§4.2 lists what stayed open). The table is kept as the record of what blocked which article.

The figures in this table are the conflicting statements as they stood before the pass, quoted from the named doc
(`MEASURED` there unless noted); the table endorses none of them.

| doc | erratum (CANDIDATES §4 wording) | blocks |
|---|---|---|
| `findings/radiance/2026-10-30-0900-vllm-redhat-mxfp4-depth-transposed.md` | 10k DFlash2 decode 122.3 vs 86.9 in 1746 (unreconciled); a third figure, 100.2, in 2232 (TOPIC-MAP T09) | S5.4, S5.1, S5.3, S4.2 |
| `findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md` | speed 2.6–3.7x vs 2.6x/3.5x; two acceptance pairs; Δ host CPU column; Axis 2 cross-model deltas | S3.1, S2.2 |
| `findings/radiance/2026-09-12-1055-vllm-radiance-r9700-evaluation.md` | eleven internal conflicts; findings 19 and 23 disagree on warm TTFT | S2.1, S4.2 |
| `findings/quality/2026-09-02-1437-mrcr-v2-qwen38-27b-q6k.md` | 12.5x vs ~13.9x; 54.3% vs 94% | S2.1, S7.1 |
| `findings/quality/2026-07-13-1657-27b-quality-at-depth-detailed.md` | §8 advises q8 at 128k, §9 warns q8 tanks lru-cache | S3.1, S2.3 |
| `findings/hipfire/2026-09-10-0100-hipfire-bench-baseline.md` and `…rocm713-final.md` | swapped model labels; verdict 1.4x vs table 1.7x | S1.2, S4.1, S4.2 |
| `findings/llamacpp/build-checks/2026-10-08-1555-…` and the other 2026-10-08 checks | metric unit; which arm failed | S1.3, S2.4 |
| `research/models-sampling/2026-10-31-1725-preserved-thinking-how-much-to-keep.md` | meta recommends k=1 without the loops its body reports | S5.3, S6.1 |
| `findings/quality/2026-07-13-1138-27b-quality-tuning.md` (new, *spot check*) | its legend says 7.1% runaway "on every uncapped cell"; its table row `jr-rb0` (budget ∞, MTP off) shows 0 | S3.0, S3.1, S1.2 §4 |

### 6.3 Status of the four published articles

All four are one shallow-prompt, reps=1 sweep of Qwen3.6-27B on llama.cpp b9950 (CANDIDATES header). None is still correct as printed.

| article | status | what overtook it, and the doc that shows it |
|---|---|---|
| `2026-07-16-27b-coding-model-on-one-amd-card` | needs an update | The 2.25x (70.3 vs 31.1 tok/s; `MEASURED`, reps=1, 2026-07-16 27b-coding-model-on-one-amd-card) compares two different GGUF files; MTP on vs off on the same file is 2.0x at 32K, 27.8 → 55.2 tok/s (`MEASURED`, 2026-07-13 27b-serving-substrate). "Pure win": MTP is not output-preserving (`MEASURED`, 2026-07-16 mtp-sampler-tax), costs wall time at 200K for a short answer (`MEASURED`, 3 depths, 2026-07-11 deep-context-35b) and lowers per-stream decode 8% at 4 streams (`MEASURED`, 2026-07-11 campaign-combo35b). Stack line: kernel 6.17 and ROCm 7.x vs today's fixpoints. Its "18.7 GiB" and "20.7 GiB" are MiB figures: the source column is "VRAM@peak MiB", 18711 for `jr-rb0` (`MEASURED`, 2026-07-13 27b-quality-tuning; *spot check*). |
| `2026-07-16-assumptions-vs-reality` | needs an update | "More than the entire 2048-token cap" for 1,736 thinking tokens (`MEASURED`, 2026-07-13 27b-quality-tuning) is wrong in the long form as well as in the teaser (CANDIDATES §4 lists the teaser only; *spot check*). "Every uncapped config ran away" conflicts with the `jr-rb0` row (§6.2). The "2048 as depth-safe default" advice is overtaken: at 64k TS is 68/75/79 at budget 1024/2048/4096 (`MEASURED`, reps=2, 2026-07-13 27b-quality-at-depth-detailed). Its flag story (assumption 3) stands and is cited by C4. |
| `2026-07-16-reasoning-budget-and-how-we-know` | superseded (duplicate) | Same sweep and same correction story as *assumptions-vs-reality*. Its announced next step (8K/16K/32K, reps=3) is not what ran; the follow-ups are 2026-07-13 27b-quality-at-depth-detailed and 2026-07-14 hardest-tasks-27b-vs-35b. Its own table lists `jr-rb0` uncapped at 0% runaway beside the "every uncapped config" sentence. |
| `2026-07-16-reasoning-budget-free-lunch` | needs an update | The headline holds for shallow prompts only: at 64k the 1024 cap is 11 pts below 4096 (`MEASURED`, reps=2, 2026-07-13 27b-quality-at-depth-detailed, via TOPIC-MAP T16), and on Qwen3.6-35B-A3B the larger budget wins, rb4096 73.3 vs rb16384 77.5, t=−5.45 (`MEASURED`, 2026-07-14 hardest-tasks-27b-vs-35b). The teaser's "rb0 produced the most thinking (1,736)" is contradicted by 2,957 and 3,690 in the article's own table (`MEASURED`, 2026-07-13 27b-quality-tuning; CANDIDATES §4). "Any Qwen3.6-class or DeepSeek-style model should show the same shape" is `INFERRED` and untagged. |

A private note (`notes/plans/2026-11-04-repo-restructure-status.md`) holds per-article keep or archive proposals; S3.0 should be reconciled with it.

### 6.4 Visual work per tier-A piece

S1.1: none needed. S1.2: reuse `d9_correction` and `fluctuation`. S2.1: one cold-vs-warm TTFT chart from the committed
`results.jsonl` of `campaigns/perf/2026-07-13-0733-27b-serving-substrate` (`bench/core/report.py` should own it; it has
no cold-vs-warm chart today, so this is a tool extension, not a hand drawing). S5.4: one bar pair for the flag A/B from the 1746 campaign rows. S5.2: a hand-drawn
timeline. S6.2: the routing table. Every SVG needs a PNG export; `docs/articles/assets/` holds the one existing PNG.

### 6.5 Where the inputs disagree

- **Date the Sly recipe dropped `HIP_FORCE_DEV_KERNARG=0` (settled 2026-11-23):** 2026-10-25 in TOPIC-MAP T12, CANDIDATES C10 and `docs/guides/vllm/historical.md`; 2026-10-24 in `docs/guides/vllm/settings.md`. Git history shows both are right about different events: the decision is dated 2026-10-24 in the profile's comment, the profile was first committed without the variable on 2026-10-25 (`fc10188`). Both guides now give both dates.
- **hipfire contention incident:** CANDIDATES C13 and TOPIC-MAP T23 say the 2026-09-10 residency incident exists only in CLAUDE.md (daemon at 4.4 GB, llama-swap ~27 GB; iron rule 15, no doc row); 2026-09-10 hipfire-final-analysis §5.3 records an invalidated result with llama-swap at 30 343 of 32 624 MB. Same day, different figures; possibly two incidents.
- **KLD arm count:** the INDEX takeaway says 15 arms (digest 01); CANDIDATES §4 says 12 distinct plus 3 floor re-runs. Use 12 + 3.
- **MRCR sample (settled):** the doc states 35 of 103 rows by `--stride 3`; a private note calls the run partial (digest 04). The committed `results/results_128k_medium.csv` has 35 rows, `row` 0 to 102 in steps of 3, so the stride sample is complete and "partial" means 35 of 103 by design.
- **C3's headline source:** CANDIDATES cites the flag A/B to a research doc that declares no campaign (digest 02); TOPIC-MAP cites the same figures to the findings doc 2026-11-04 ornith15-radiance-vs-sly-35b-27b. Quote the findings doc.
- **Readiness labels:** CANDIDATES calls C1 "ready after a confirm pair" and C13 "needs fixes"; TOPIC-MAP puts them in Track C and Track D. This file follows TOPIC-MAP.
- **q8_0 KV in KL:** digest 01 summarises "no KV cost"; TOPIC-MAP T05 has the UD-Q4_K_XL difference resolved at +0.0009 [+0.0002, +0.0018] (`MEASURED`, 2026-11-09 27b-arms-kld). S2.3 quotes both arms.

---

## 7. Open decisions for the owner

Items 3, 4 and 8 were decided 2026-11-23. The next steps and the improvement ideas for the following sessions are in
`docs/analysis/2026-11-23-1340-article-plan-next-steps.md`.

1. **First post.** *Recommended: S1.1, the setup and method piece, then C2.* Alternative: C2 first as in TOPIC-MAP §6, with the setup as a paragraph inside it.
2. **C3 before or after a correctness check.** *Recommended: run the short check first* (greedy token agreement or a few TS tasks, `triton_unfused` vs EMULATION; C, S). The problem catalog records that this backend runs BF16 activations instead of the checkpoint's quantized ones and that no AMD or vLLM source recommends it (digest 03, story C3), and a "one flag" headline invites readers to set it. Alternative: publish speed-only with that sentence in the first screen. (Open since 2026-11-17, TOPIC-MAP §6.)
3. **The four published articles.** Decided 2026-11-23: they get fixed, in a new session (edit list: S3.0 in `series-s3-quality-at-depth.md`). The form is still to confirm. *Recommended: dated correction notes in three, archive* reasoning-budget-and-how-we-know *as a duplicate, and let S3.1 carry the depth result.* Alternative: rewrite all four on the current stack, which needs S3.2's data.
4. **Where the long form lives.** Decided 2026-11-23: `docs/articles/` for now, as the four published pieces already do: the full article `YYYY-MM-DD-<slug>.md`, the short post `linkedin/<same name>.md`, chart PNGs in `assets/` (the CLAUDE.md map says so). Still open: what a post links to while the repo is private. The private restructure plans (`notes/plans/2026-11-06-repo-restructure-plan.md`) hold the public-repo decision and its blockers.
5. **GPU order.** *Recommended: C1 pair and arms-speed on night 1, KV curve on night 2, production-trio TS-TDD after.* This is TOPIC-MAP's Track C order.
6. **S4.1, the hipfire piece.** *Recommended: publish it as a short, version-pinned case study after the errata; whether to notify the upstream project first is yours to decide.* Alternative: keep it as §2 of C7 only.
7. **S5.3 (C8) as a case study now or a result later.** *Recommended: case study after the doc fixes, quality stated as open; add the second δ 0.5 repetition when the card is free.*
8. **`docs/analysis/` in the repo map.** Done 2026-11-23 (owner OK): one entry in the CLAUDE.md map. The name was used before the 2026-11-06 restructure for what is now `docs/findings/`, and `docs/guides/vllm/README.md` still uses it in that sense (CANDIDATES §4).
