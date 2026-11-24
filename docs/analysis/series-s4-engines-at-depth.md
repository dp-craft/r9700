# Series S4 — engines at depth: article skeletons
**Updated 2026-11-23** after the errata pass on the source reports (CANDIDATES §4 tags; markers dated 2026-11-23 in the reports).

**Date:** 2026-11-23. **Plan:** `2026-11-23-0830-article-series-analysis.md` §3.4 (tiers, errata and measurements are defined there). Every number below is copied with its tag from `TOPIC-MAP.md`, `CANDIDATES.md` or the source report section named beside it, and nothing has been recomputed. Labels are `YYYY-MM-DD slug`.

## Series card

- **Reader:** people evaluating inference engines on one card: llama.cpp operators thinking about switching, vLLM or Radiance users, anyone who reads a single-depth engine benchmark.
- **Arc:** The first alternative engine (hipfire 0.3.0-beta, September) won short-context decode and lost prefill at depth (S4.1). That evaluation is where iron rule 16 came from, and S4.2 generalises it: prefill and decode decay as power laws with exponents that differ by engine, so rankings flip with depth, workload and output shape. S4.3 applies the rule to the engines in production today, all on Qwen3.8-27B, measured on the same day.
- **Reading order vs publishing order:** read S4.1 → S4.2 → S4.3. Publish S4.3 first, at slot #10 of AN §5, with S4.2 as its method companion. If the arms-speed campaign has not run by then, S4.2 takes slot #10. S4.1 comes after the first ten, because owner decision 6 (AN §7) is still open.
- **Link chain:** S2.1 (prefix reuse) → S4.3 · S4.3 → S6.3 (the stack we would run) · S4.2 ↔ S4.3 (method ↔ current data) · S4.1 → S4.2 (where the rule came from) · every post → S1.1 (setup and rules). S4.3's Sly rows may also settle the 27B decode conflict behind S5.1 (AN §6.2).
- **Every post repeats:** the AN §6.1 stack line, plus these series items:
  - the engine version as a build hash or image tag (hipfire 0.3.0-beta `800ddf7`; llama.cpp `6fdd0ac` or `b11448-vulkan-1.4.363.0`; Sly and Radiance image tags with digest);
  - the quant per engine (the engines never share a file);
  - the KV type per arm (f16, q8_0 or fp8);
  - the power cap (210 W in rocm713, 2232 and 1746; check the others);
  - the depth range, with the fit range, exponent and R² beside each rate;
  - "cold" or "warm" on every prefill and TTFT figure;
  - the reps per cell.

---

## S4.1 — Evaluating a new engine: hipfire 0.3.0-beta on RDNA4

**Tier:** A (the hipfire baseline and rocm713 errata are handled; owner decision 6 on publishing a critical piece about a beta is still open) · **Sources:** new; T10, C7 §2/§2b; digest 03 stories A1, B2, C1, E1, E4, E5, I3, J4 · **Publishing slot:** after the first ten (AN §5: "… S5.1, S4.1, S1.4 …") · **Size:** long form ~100 lines, teaser ~1,450 chars

**Hook:** "A new engine decoded 81% faster than llama.cpp on our AMD card. At 73k tokens of context it prefilled at 80 tok/s. llama.cpp did 594."
(120.00 vs 66.32 tok/s `MEASURED`, 2026-09-10 hipfire-bench-rocm713-final, on ROCm 7.13; 80.5 vs 594 tok/s `MEASURED`, 2026-09-10 hipfire-final-analysis §3.2.)

**Thesis:** The hipfire 0.3.0-beta evaluation had four results:
- a decode win that depends on the shape of the output;
- a prefill cliff that turned out to be a dispatcher threshold;
- a prefix cache that is worth nothing once two agents share the engine;
- GPU faults that `/health` never reports.

All four hold for this version only, so the post is a version-pinned case study.

**Outline**
1. *Why try another engine, and the setup.* hipfire is a separate engine (its own quant formats, a daemon, 222 config keys), not a llama.cpp backend. The setup was `qwen3.8-27b.mq4-pro` against llama.cpp Vulkan `6fdd0ac` Q4_K_XL, under a 210 W cap. Evidence: final-analysis header and §2; rocm713 header. rocm713 ran on ROCm 7.13 and final-analysis on ROCm 10.0 after the same campaign upgraded (rocm713 SUPERSEDED note, 2026-11-23: its numbers predate the ROCm 10 data and are not quoted without it), so name the ROCm beside each figure.
2. *The decode win, and where it ends.* The win: 120.00 vs 66.32 tok/s on a 512-token cap, hipfire with DFlash on vs llama.cpp with MTP (`MEASURED`, rocm713 §Fair comparison). Where it ends:
   - at 3k in / 10k out the two engines tie, 199.4 vs 202.0 s (`MEASURED`, final §9b);
   - at 18k–73k llama.cpp + MTP decodes 55.9–41.4 tok/s against hipfire DFlash's 21.9–11.4 (`MEASURED`, final §3.3).
   
   The speed of speculation depends on the output text. The n-gram draft decoded at 119.0 tok/s when the model copied text and at 14.5 when it composed new text (`MEASURED`, final §3.4).
3. *The prefill cliff was a dispatcher threshold.* Above 32,768 tokens the fast prefill kernel silently gives way to a legacy kernel. Two config flags raise 73k prefill from 80.5 to 146.7 tok/s, 1.82x, median of five runs (`MEASURED`, final §3.1). Lesson: sample on both sides of a suspected threshold (§10).
4. *Still behind at depth.* Prefill decay exponents, measured at 18k–73k: llama.cpp f16 −0.294 vs hipfire −0.797 with the fix and −1.324 at default (`MEASURED`, final §3.2). "The short-context number of one engine is the long-context number of the other." This section hands off to S4.2.
5. *A prefix cache that is zero under two agents.* A 400-character follow-up costs 52.4 s, the same as a cold turn, when two agents share one daemon (`MEASURED`, final §3.6). A single growing conversation does reuse its prefix: the second turn costs 0.4–2.4 s against 33–35 s cold (`MEASURED`, final §9b). Lesson: probe the cache with an interleaved A/B/A sequence.
6. *A healthy `/health` in front of a wedged daemon.* 7 of 19 draft-free boots faulted in a gfx12 WMMA GEMM (`MEASURED`, final §4.1). A warm-up did not prevent it, and a second model faulted in a different kernel (§9b). Lesson: a liveness probe has to touch the GPU (iron rule 15).
7. *Traps in a 222-key config.*
   - Setting `cask.enabled=false` silently cost 6.4x on coding decode (`MEASURED`, final §5.1).
   - CASK lost 47% of prefill after the ROCm upgrade (`MEASURED`, same section).
   - A regression was announced and then retracted (§4.4).
   - The vendor's headline 258 tok/s came from a synthetic prompt (final §10; the vendor figure is `CLAIMED`).
   - `install.sh` exits 0 on a failed build (rocm713 §Operational findings).
8. *Verdict, and what would make us re-test.* Use it for a single agent at short-to-medium context. Do not use it for interleaved or unattended work. Re-test when a release changes the prefill dispatcher or the fault rate (TOPIC-MAP T10).

*Relation to C7:* this is a new article. It uses C7 §2/§2b only for sections 3–4, and adds the decode, cache, stability and configuration-trap material that C7 cannot carry.

**Key numbers**

| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| short-context decode, hipfire DFlash vs llama.cpp MTP | 120.00 vs 66.32 tok/s (+81%) | `MEASURED` | 2026-09-10 hipfire-bench-rocm713-final, §Fair comparison | quotable only as the ROCm 7.13 figure, with the SUPERSEDED note stated (2026-11-23; the campaign README says these numbers are superseded). The ROCm 10 rerun of the same 512-token probe decodes 156.9 tok/s (`MEASURED`, committed `results/rocm10-dflash-on-nosidecar.jsonl` summary row of the campaign; in no report); llama.cpp was not re-measured beside it, so no ROCm 10 ratio exists. Quote it beside the 3k/10k tie and the 18k–73k table, or the "win" reads as general |
| prefill fix at 73k | 80.5 → 146.7 tok/s, 1.82x (range 1.79–2.27x, median of 5) | `MEASURED` | 2026-09-10 hipfire-final-analysis §3.1 | quotable |
| prefill exponents 18k–73k (4 depths) | llama.cpp f16 −0.294 (R² 0.992); hipfire fixed −0.797 (0.939), default −1.324 (0.961) | `MEASURED` | same doc §3.2 | quotable, with the fit range |
| two agents, 400-char follow-up | 52.4 s vs 53.4 s cold | `MEASURED` | same doc §3.6 | quotable. The doc's "about seven minutes per agent switch at 73k" is an extrapolation and must be tagged `INFERRED` (TOPIC-MAP T10 files it under `MEASURED`) |
| draft-free boots that faulted | 7 of 19 (37%), `/health` ok | `MEASURED` | same doc §4.1 | quotable |
| long single turn, 3k in / 10k out | 199.4 vs 202.0 s (tie) | `MEASURED` | same doc §9b | quotable |
| llama.cpp prefill lead | verdict 1.4× at 6.4 k (858.35 / 615.30) and 2.0× at 70 k (595.12 / 292.90, CASK on), both against hipfire DFlash off; the table's 1.7× at 6.4 k is against DFlash on (497.10); CASK off at 70 k: 3.2× (595.12 / 186.20); the "70 k" prompt is 55,152 tokens; llama.cpp arm: Q4_K_XL, q8_0 KV, ctx 130k, MTP on (the doc's run metadata), not the f16 arm of final-analysis §3.2 | `MEASURED` rates, `INFERRED` ratios | rocm713 §Verdict (CORRECTED 2026-11-23 note), §Fair comparison (CORRECTED 2026-11-23 note: its 70 k rows are DFlash off although the column is headed "DFlash on") | quotable (resolved 2026-11-23: the 1.4× verdict stands) |

**Visuals.** Nothing is committed: the hipfire campaign has 0 SVGs and no `results.jsonl` (digest 02, judged by name). Charts to make:
- a log-log prefill chart from the §3.2 table;
- a two-agent wall-time bar from §3.6.

No tool covers either chart, because `bench/core/report.py` reads `results.jsonl` and `campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation` has none. Recommendation: commit the §3.1/§3.2 rows as `results.jsonl`, so that `report.py` can own the chart. A hand-made chart is the fallback, and the reason must be stated.

**Do not claim**
- Anything about hipfire beyond 0.3.0-beta `800ddf7`, or about any model other than `qwen3.8-27b.mq4-pro`. That is a different quant from llama.cpp's Q4_K_XL, so the comparison is between deployments, not quants.
- Absolute decode as the card's capability. Every decode figure is throttled under the 210 W cap (final §3.3).
- That hipfire "decodes faster" in general. It wins at a short 512-token cap and ties at 3k/10k. In the 18k–73k table it loses to llama.cpp + MTP.
- The 164k projections (~476 vs ~28 tok/s). They are `INFERRED`, 2.2x beyond the data.
- rocm713's "single-core CPU-bound" cause. The same-day final analysis replaced it with the dispatcher threshold (digest 01, turning point 14).
- The 4.4 GB residency incident. It is CLAUDE.md prose only and differs from final §5.3, which records llama-swap holding 30,343 of 32,624 MB (AN §6.5).
- MTP's 5.2–6.4x loss as a 27B result. It was measured on the 35B.

**Before writing**
- [x] rocm713: verdict and ROCm header (done in the errata pass 2026-11-23: the verdict "1.4× at 6.4 k, 2.0× at 70 k" stands, both against DFlash off; the table's 1.7× is against DFlash on; ROCm 7.13 is right for this doc, with a SUPERSEDED note pointing to final-analysis for ROCm 10.0) (AN §4.2, §6.2).
- [ ] rocm713: decode "1.9–2.4x" (L18) → 1.8x and 2.4x (digest 03 I3). Untouched by the pass: still reads "1.9–2.4× faster decode"; quote the table rates (120.00 vs 66.32) instead of the range.
- [x] hipfire-bench-baseline: fix the swapped model labels (done in the errata pass 2026-11-23: headline table now Qwen3.8-27B Q4_K_XL decode 56.92 / prefill 805.65, Qwen3.6-27B Q4_K_M 54.90 / 843.33; Qwen3.6, not Qwen3.8, never finished coding; 99.7% MTP acceptance is on Qwen3.8) (AN §4.2, §6.2).
- [ ] Get owner decision 6: publish as a short case study, and whether to notify upstream first (AN §7).
- [ ] Tag "seven minutes per switch" as `INFERRED` in TOPIC-MAP T10 (new; listed in the result file).
- [ ] Decide which contention incident the post cites: final §5.3 (doc-backed) or the CLAUDE.md one (AN §6.5).

**Teaser angle:** the beta engine that won the benchmark we ran first and lost the ones that matter to an agent; five lessons for evaluating any engine.
**Forward link:** S4.2, which turns the hipfire depth curve into the depth rule.

---

## S4.2 — Depth is a variable: engine rankings that flip with context depth

**Tier:** A (rocm713 and the 0900 errata are handled; better after S4.3's data, as before) · **Sources:** C7, T07 · **Publishing slot:** #10 of AN §5 if S4.3 has not run; otherwise the companion that follows S4.3 · **Size:** long form ~120 lines, teaser ~1,550 chars

**Hook:** "One engine's short-context prefill rate is the other engine's long-context rate. hipfire's best draft-free 18k prefill is 569–606 tok/s; llama.cpp f16 still sustains 594 tok/s at 73k." (`MEASURED`, 2026-09-10 hipfire-final-analysis §3.2)

**Thesis:** Prefill and decode decay as power laws, and the exponent differs by engine. A comparison at one depth is therefore not a result: it can pick the wrong engine, and the gap it reports can be several times too small.

**Outline**
1. *The method.* Use ≥4 depths, fit on log-log axes, and report the exponent and R² beside every rate. A projection carries `INFERRED` and the fit range (iron rule 16). A cold prompt is a different request shape from a growing conversation (iron rule 17). Evidence: CLAUDE.md rules 16–17; 2026-10-22 vllm-sly-mxfp4-depth §Results is a clean-ish example (prefill k −0.206, R² 0.845, n=4, `MEASURED`).
2. *Flip 1, prefill: hipfire vs llama.cpp.* 901 vs 469 tok/s at 18k (1.9x) becomes 594 vs 80.5 at 73k (7.4x) (`MEASURED`, final-analysis §3.2, rates as listed in CLAUDE.md rule 16). The dispatcher fix narrows the gap but does not close it (§3.1).
3. *Flip 2, decode: vLLM vs llama.cpp.* llama.cpp leads by 60% at 8k and trails by 25% at 98k, and the two cross near 40k (`MEASURED`, 2026-09-12 vllm-window-budgets-and-rocm-knobs §B1). This compares two deployments: llama.cpp runs q8_0 KV, and the windows differ.
4. *Flip 3, same depth, different workload.* At 8k radiance leads on agentic-8000 by +26% and llama.cpp leads on codereview-8000 by +49% (`MEASURED`, different runs, 2026-09-12 vllm-radiance-r9700-evaluation). Quote only these rows. The "degrades with depth" claim in that doc was withdrawn.
5. *Speed-ups also move with depth.* Two results, shown side by side and not generalised: the trend follows the no-spec baseline.
   - DFlash2 over no-spec falls from 6.78x at 10k to 4.63x at 100k (`INFERRED` ratios, 0900; 3 depths, so no exponent under iron rule 16; n=2 reps that differ by 14% at 10k).
   - On another checkpoint the same ratio rises from 4.0x at 8k to 5.6x at 136k (`MEASURED`, 1406).
   
   MTP raises decode by +14.5% at 8K and +35.1% at 200K, yet costs +16.7 s of wall time at 200K for 256 tokens (`MEASURED`, 3 depths, 2026-07-11 deep-context-35b).
6. *Projection discipline.* What a 4-point fit can say at 164k: ~476 vs ~28 tok/s, `INFERRED`, 2.2x beyond the data. Exponents also move with the build: ROCm prefill exponent −0.315 (R² 0.95) → −0.210 (R² 0.80) from b10375 to b10909, 4 points over 4096–30720 (`MEASURED` fit, 2026-09-11 llamacpp-b10909-build-check).
7. *What to ask of any engine benchmark.* A checklist, plus a pointer to S4.3 as the current data.

*Departure from C7's outline:*
- Section 4 quotes only 1055's two workload rows.
- Section 5 gives both DFlash2 trends with the baseline explanation.
- The title drops "160k", because no flip was measured that deep (the deepest flip point is 98k).
- Section 7 is new.

**Key numbers**

| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| prefill flip, hipfire default vs llama.cpp f16 | 18k 469 vs 901; 73k 80.5 vs 594; exponents −1.324 (R² 0.961) vs −0.294 (0.992), 4 depths 18k–73k | `MEASURED` | 2026-09-10 hipfire-final-analysis §3.2 | quotable |
| 164k projection | ~28 vs ~476 tok/s | `INFERRED` (2.2x beyond data) | same §3.2 | quotable only with the tag and the 18k–73k fit range |
| decode flip | llama.cpp 67.40 → 35.43 (−0.257, R² 0.965); vllm-radiance 42.11 → 44.32 (+0.035, R² 0.208); 8k–98k, 4 depths, 3 reps | `MEASURED` | 2026-09-12 vllm-window-budgets-and-rocm-knobs §B1 | quotable as a deployment comparison (KV, window and quant are not matched; TOPIC-MAP T07) |
| workload flip at 8k | radiance +26% (agentic-8000), llama.cpp +49% (codereview-8000) | `MEASURED`, different runs | 2026-09-12 vllm-radiance-r9700-evaluation §Findings | fix first: quote only these rows (1055 has eleven conflicts, AN §6.2); call it suggestive |
| DFlash2 speed-up vs depth | 6.78x → 4.63x (10k → 100k, Sly 1.8.1; 3 depths, no exponent, n=2 reps with a 14% spread at 10k) vs 4.0x → 5.6x (8k → 136k, Sly 1.6.0) | `INFERRED` ratios of `MEASURED` p50 / `MEASURED` | 2026-10-30 vllm-redhat-mxfp4-depth-transposed §Summary; 2026-10-22 vllm-sly-mxfp4-dflash §What moved the needle | quotable as ratios, with the open conflict stated if any 10k absolute is quoted: 0900 Limits now reads "no decay exponent is quoted for [the 3-depth runs]; the 4-depth Cactus δ 0 rerun does quote steps/s exponents: DFlash2 −0.068, R² 0.90" (CORRECTED 2026-11-23); the 10k decode figures 122.3 / 100.2 / 86.9 carry an OPEN CONFLICT note (2026-11-23): 100.2 vs 86.9 is within request-to-request spread at this n, 122.3 vs δ 0 is the δ 0.5 acceptance gain |
| MTP gain vs wall time | +14.5% (8K) → +35.1% (200K) decode; 200K wall 158.1 → 174.8 s | `MEASURED`, 3 depths, REPS=2 | 2026-07-11 deep-context-35b §What moved the needle, §Consequences 2 | quotable as 3 depths with no exponent; the run is Qwen3.6-35B-A3B on b9950 |
| llama.cpp prefill lead at 6.4k / 70k | verdict 1.4× at 6.4 k and 2.0× at 70 k, both against hipfire DFlash off; table 1.7× at 6.4 k against DFlash on; the "70 k" prompt is 55,152 tokens; llama.cpp arm on q8_0 KV, ctx 130k, MTP on | `MEASURED` rates, `INFERRED` ratios | 2026-09-10 hipfire-bench-rocm713-final §Verdict (CORRECTED 2026-11-23 note) | quotable (resolved 2026-11-23: the 1.4× verdict stands); name the DFlash arm beside each ratio |

**Visuals.** By name (digest 02; I opened only the 2232 doc, which embeds `depth_decode.svg`), `depth_decode` and `depth_prefill` exist in:
- `campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth/results/charts/`;
- `campaigns/perf/2026-10-22-1324-vllm-sly-mxfp4-depth/results/charts/`;
- `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/charts/`;
- the 0900 family.

They do not show the hook. Charts to make:
- the hipfire flip on log-log axes, from the hipfire campaign (it has no `results.jsonl`; same tool gap as S4.1);
- the 1535 B1 decode flip. Its campaigns have no `results.jsonl` by digest 02 (verify before deciding);
- the 2200 MTP wall-time chart. That campaign has a `results.jsonl` and 0 SVGs, so `bench/core/report.py` should own it.

Recommended tool change: a log-log mode in `report.py` that draws the fit and writes the exponent and R² in the legend (iron rule 16). Digest 02 could not confirm that the existing charts are log-log.

**Do not claim**
- A universal exponent. Each fit has 4 points over 18k–73k or 8k–98k, on one model and one build per arm.
- That any flip happens at 160k. None was measured past 98k.
- That 1535's decode flip is an engine effect alone. The two arms differ in KV precision, window and engine at once (§B1 "plausible cause", `INFERRED`).
- That a DFlash2 speed-up shrinks, or grows, with depth in general.
- That these rankings describe today's stack. They come from llama.cpp `6fdd0ac` / b9950 / b10909 and vllm-radiance 0.9.3; S4.3 is the current data.
- That any of this applies to Qwen3.8-27B where the source used Qwen3.6-35B-A3B (2200).

**Before writing**
- [x] rocm713 1.4x → 1.7x (done in the errata pass 2026-11-23, resolved the other way: the 1.4× verdict stands, both 1.4× at 6.4 k and 2.0× at 70 k are against DFlash off; the table's 1.7× is against DFlash on) (AN §4.2; C7 gaps).
- [x] 0900: the "no exponent quoted" sentence, and the 10k decode figures 122.3 / 100.2 / 86.9 (done in the errata pass 2026-11-23: Limits now names the δ 0 rerun's −0.068, R² 0.90; the decode figures carry an OPEN CONFLICT note: 100.2 vs 86.9 within request-to-request spread at this n, 122.3 is δ 0.5; a rerun with δ, ctx, template, temperature and statistic held fixed would settle it) (AN §6.2).
- [ ] State the 0900 OPEN CONFLICT (noted 2026-11-23) if the article quotes any DFlash2 10k absolute; otherwise quote only the ratios.
- [ ] 1055: quote only the listed workload rows and name no warm-TTFT winner (AN §4.2, §6.2).
- [ ] Say that the DFlash2 depth trend follows the no-spec baseline (AN §3.4; TOPIC-MAP T07).
- [ ] Prefer to write after S4.3's data exists (AN §5 difference 5).

**Teaser angle:** "Our first engine comparison would have picked the wrong engine. The gap was 1.9x at 18k and 7.4x at 73k." One caveat paragraph covers the fit range and the old builds.
**Forward link:** S4.3, the current engines with the same method applied.

---

## S4.3 — Three engines, one model, one day: llama.cpp, Sly and Radiance on Qwen3.8-27B

**Tier:** C · **Sources:** new; T07, T08, T09, T20 · **Publishing slot:** #10 of AN §5 · **Size:** long form ~125 lines, teaser ~1,550 chars

**Hook (shape once the data exists):** "We put the three engines we actually run on the same 27B model, measured on the same night at four depths from 8k to 200k. At 8k, X wins prefill. At 200k it is Y." Every value is `to measure`.

**Thesis:** This is the comparison the repo has never had: same checkpoint, same night, ≥4 depths, a growing conversation, n=2 cells, and a prefix-reuse verdict per engine. It gives the current ranking, says where the ranking flips, and puts a speed number beside each arm's KLD fidelity.

**Outline** (written around the result the campaign would produce; recipe: `campaigns/perf/2026-11-13-1143-27b-arms-speed/README.md` and `spec.json`)
1. *The setup, and what "one model" means.* One checkpoint, Qwen3.8-27B, appears in a different format on each engine:
   - llama.cpp b11448 Vulkan: UD-Q4_K_XL, UD-Q6_K and Q8_0 GGUFs, with q8_0 KV;
   - native Radiance 1.17.0 (and 1.11.0 for arm `a`): MXFP4 and IQ4R `.rad` files, fp8 KV;
   - Sly image `1.11.0-rocm10.1`: RedHat MXFP4, ± DFlash2, fp8 KV.
   
   Every arm equals its KLD arm, at ctx 260000 and np 2 (README §Goal). The sampling settings are explicit and identical across engines (README §Decisions). Evidence: `spec.json` pins (sha256 of each file, image digests).
2. *Cold depth ladder.* Prefill and decode at 8k / 32k / 100k / 200k, 3 reps (5 for spec arms), with an exponent and R² per arm. The q8 reference arm runs to 60k. Evidence: to be measured: ladder cells.
3. *Where the ranking flips.* The crossing depths between arms, or "no flip in 8k–200k". Evidence: to be measured.
4. *A growing conversation.* 10k to ~205k in 20k steps, prior turns cached. It gives per-turn TTFT and new-token prefill, and a verdict per engine: reuse "yes", "partial" or "no" (iron rule 17). This links back to S2.1. Evidence: to be measured: conversation cells.
5. *Two agents on one card (n=2 at 32k).* Aggregate and per-stream decode against solo. This is the first point of the T20 grid. Evidence: to be measured.
6. *Speculation per engine.* Acceptance and decode for DFlash2 (Sly `d`), Radiance k=7 vs k=0 (`c` vs `c0`), and llama.cpp MTP (`q4mtp`). Prior evidence for context: Sly 1.9.1 DFlash2 at δ 0 decodes 100.2 / 73.9 / 93.9 / 80.5 tok/s at 10k/50k/100k/145k, mean of 2 at 210 W (`MEASURED`, 2026-10-30 vllm-redhat-sly191-d0-dflash-depth §Summary). That is a different image tag, so it is history, not a baseline.
7. *Memory and headroom per arm.* Peak VRAM and GTT as sampled (`vram_sampler.py`, `results/boots.jsonl`), and residency against the working set. Evidence: to be measured.
8. *Choose when.* A decision table that joins speed (this run) to fidelity (2026-11-09 27b-arms-kld) per arm, plus a "what we have not proven" section. The report design is in the private plan file `2026-11-12-1200-27b-arms-speed-campaign-plan.md` (named by file only).

**Key numbers**

| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| prefill exponent and R² per arm, 8k–200k | — | — | arms-speed `results/results.jsonl` (ladder cells) | to measure: arms-speed minimal tier |
| decode per arm at 8k / 32k / 100k / 200k | — | — | same | to measure: arms-speed minimal tier |
| prefix reuse per engine (yes / partial / no), per-turn TTFT | — | — | same (conversation cells) | to measure: arms-speed `*-conv` cells |
| n=2 aggregate vs solo at 32k | — | — | same (`*-d32000-n2`) | to measure: arms-speed `*-n2` cells |
| prior 27B Sly DFlash2 decode at 10k | 122.3 (Sly 1.8.1, δ 0.5, ctx 110000, slower of 2 reps) / 100.2 (1.9.1, δ 0, ctx 262000, temperature 0.2, mean of 2) / 86.9 (1.9.1, ctx 262000, mean of 3, temperature 1.0, `dp-sharp`; δ not stated in the doc, its script sets `CACTUS_DELTA=0`) | `MEASURED` | 0900 / 2232 / 1746 (TOPIC-MAP T09) | do not quote: OPEN CONFLICT, noted 2026-11-23 in 0900 and 1746 (100.2 vs 86.9 within request-to-request spread at this n; 122.3 is the δ 0.5 gain; unsettled until a matched rerun), and the campaign runs a different image tag |
| q6k load at ctx 260000/2 | 31008 MiB at ready, 833 MiB GTT boot peak | `MEASURED` | arms-speed README §Known risks (KLD round 3 `boots.jsonl`) | quotable only as a risk note, not as the run's memory figure |
| run time of the minimal tier | ~7–8 h | `INFERRED` | arms-speed README §Runtime | quotable as a plan figure only |

**Visuals.** None exist until the run. `run.sh` auto-runs `bench/core/report.py`, which writes `results/charts/*.svg`, `appendix.md` and `gpu_peaks.json`. The planned chart set is in the private plan (named by file only). The hero chart should be log-log prefill vs depth with all arms; it needs the `report.py` log-log mode recommended in S4.2. Export it to PNG for LinkedIn (AN §6.1).

**Do not claim**
- "Same quant" or "same KV". Formats and KV types differ per engine by design. This compares deployments matched to their KLD arms.
- Anything about llama.cpp f16 KV. The llama.cpp arms use q8_0, which decays faster (−0.499 vs −0.294 in 2026-09-10 hipfire-final-analysis §3.2), and the f16 sidecar arm is full-tier only.
- Anything past 200k cold or ~205k in the conversation, except as `INFERRED` with the fit range.
- Two-agent results at 100k (full tier only, README §Decisions).
- Anything about Sly MTP, llama.cpp ROCm or hipfire (out of scope, README).
- Radiance results that are sensitive to repetition, unless the smoke confirmed its penalty key (README: `rep_key=UNVERIFIED`).
- A ranking from n=1 boots. The minimal tier has one boot per arm; a second boot is full tier.

**What kills the article:**
- fewer than 4 valid ladder depths on any engine family, through INCOMPLETE min-gen cells, quarantined Memory-Fault rows, `residency=low` or a `DRIFT` sentinel above 5%;
- the identity or pin gate showing that a server ran something other than the pinned build or image.

If the run is clean and no ranking flips, the article still stands, with the hook "the ranking held from 8k to 200k" and the exponents as the result.

**Before writing**
- [ ] Get the owner's GO for the smoke, then for the minimal run (AN §4.3 row S4.3; AN §7 decision 5; README §How to run).
- [ ] The smoke shows every item listed in README §How to run step 2: the identity gate, the dp-sharp render, the radiance penalty key and `cached_tokens` per engine.
- [ ] Write up with `/benchmark-results`, memory column included, then `docs/reindex.py` (AN §4.3).
- [ ] Settle the Sly version: AN §3.4/§4.3 and TOPIC-MAP T07 say Sly 1.9.1, but `spec.json` pins `vllm-sly-radiance:1.11.0-rocm10.1` (new, see result file).
- [ ] Decide whether the Sly `d` rows settle the S5.1 decode conflict (AN §6.2) or only add a fourth figure.

**Teaser angle:** the scoreboard for the engines in use today, with the depth at which the winner changes and which engine actually reuses an agent's prefix.
**Forward link:** S6.3, the stack we would run today.
