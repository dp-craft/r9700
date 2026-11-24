# Series S7 — Fidelity and recall: article skeletons

**Updated 2026-11-23** after the errata pass on the source reports (CANDIDATES §4 tags; markers dated 2026-11-23 in the reports).
**Date:** 2026-11-23. **Plan:** `2026-11-23-0830-article-series-analysis.md` §3.7 (tiers, errata and measurements are defined there). Every number below is copied with its tag from `docs/articles/CANDIDATES.md`, `docs/articles/TOPIC-MAP.md`, the plan, or the named section of the source report, which was opened to confirm it; doc labels are `YYYY-MM-DD slug`.

## Series card
- **Reader:** people choosing a quant, a KV type or a context size for a local coding model; people who build KL or long-context comparisons and want to know what they can trust.
- **Arc:** Two direct measurements of what long context and quantization cost on one 32 GB card. Recall at the deepest MRCR v2 bucket holds, and its failures are counting errors (S7.1). Teacher-forced KL against Q8_0 ranks quants and engines where task scores cannot, and the 4-bit format sets the distance (S7.2). Every KL number so far is short-context; whether that distance grows with depth is the open question (S7.3).
- **Reading order vs publishing order:** read S7.1 → S7.2 → S7.3 (the plan's arc). Publish S7.2 first at slot #9, then S7.1 after the first ten (second in that list), then S7.3 late, after its campaign exists (AN §5).
- **Link chain:** S1.2 (method, slot #3) → S7.2 → S7.1 → S7.3. S7.1 also links back to S2.1 (the MRCR prefix-reuse figure) and S7.3 back to S2.3 (the f16 vs q8_0 speed curve).
- **Every post repeats:** checkpoint exactly as the doc names it (Qwen3.8-27B here; never Qwen3.6-27B); quant and file per arm; engine build or image tag per arm (llama.cpp `b11448-ab09ea4` Vulkan SDK 1.4.363.0; Sly `1.11.0-rocm10.1` and `1.8.1-rocm10.1`; radiance `1.11.0` and `1.17.0`; for MRCR, llama.cpp master `6fdd0ac` Vulkan behind llama-swap v240); KV type per arm (f16, q8_0 or fp8); context or prompt length; n (35 MRCR samples; 128 prompts × 32 positions per KL arm); temperature; CI method (MRCR ±1.96 SE; KL cluster bootstrap by prompt); "KL is closeness to Q8_0, not task correctness"; the stack line of AN §6.1.

---

## S7.1 — MRCR v2 at 131K on one 32 GB card
**Tier:** A (the MRCR errata are handled; the leaderboard rows stay `CLAIMED` from aggregator sites) · **Sources:** C11 / T17 · **Publishing slot:** after the first ten (second in the AN §5 tail) · **Size:** long form ~95 lines, teaser ~1,400 chars
**Hook:** "On the deepest MRCR v2 8-needle bucket, ~131K tokens, a 27B at Q6_K on one 32 GB card scored 0.850. 30 of 35 samples were at or above 0.90, and not one landed between 0.10 and 0.90."
**Thesis:** On the deepest MRCR v2 8-needle bucket a local Qwen3.8-27B Q6_K lands in the published frontier band, and its failures are wrong-instance picks reproduced flawlessly, not context loss.

**Outline** (departs from C11 in three ways: conclusion 4, "Q6_K did not break retrieval", becomes a limit, not a finding; the Gemma row is no longer called the clean comparison; the leaderboard table moves after the limits)
1. **What MRCR v2 asks.** Reproduce the *n*-th instance of a repeated request among 8 near-identical needles; random relevant pick scores ~0.15, random any-response ~0.01 (`CLAIMED`, MRCR repo README, via 2026-09-02 mrcr-v2-qwen38-27b-q6k §1 Noise floor).
2. **Setup.** One bucket, 130,870–130,875 GDM tokens = 132,992–132,998 Qwen tokens; 35 of 103 rows, `--stride 3`, effort medium, temp 1.0, no tools; q8_0 KV at `-c 204800`, MTP on, `--no-context-shift` (`MEASURED`, same doc §1 Subset, §2 Serving configuration). The stride sample is complete: the committed CSV holds rows 0–102 step 3 and the run took 1928 s of its 3300 s budget (`INFERRED` from `results/results_128k_medium.csv` and the doc headline; the doc now states it, NOTE 2026-11-23: 35 rows, `row` 0 to 102 in steps of 3).
3. **The score.** 0.8500, 95% CI ±0.113, median 0.9914, 0 errors (`MEASURED`, §3 Score).
4. **Bimodal, not degraded.** 30/35 ≥ 0.90, 0 in 0.10–0.90, 5/35 < 0.10; the failures score 0.013–0.036 (`MEASURED`, §3 distribution).
5. **What a failure looks like.** Row 9, 0.0128: correct hash, flawless reproduction of a different instance (`MEASURED`, §3 failure example).
6. **What it cost.** Prefill 294 tok/s and decode 30.5 tok/s at 131K vs 813 / 45.9 at a moderate-context bench (`MEASURED`, §3 Throughput; label the bench as a different request shape); prefix reuse cut per-sample time 551 s → median 39.5 s, a ~12–14× speed-up (`INFERRED`, §3 Throughput, CORRECTED 2026-11-23: 14.0× including sample 1's ~70 s cold load, ~12.2× for prefill caching alone); VRAM 29.54 GiB loaded, 30.42 GiB under prefill (`MEASURED`, §3 VRAM). Why q8_0 KV: the f16 row left 123 tokens of margin.
7. **Reading leaderboards against it.** Published 128K figures are cumulative up-to-128K aggregates from third-party aggregators; this is the pointwise deepest bucket; "same band", not "ties" (doc §4, four caveats).
8. **What we have not proven.** One bucket, one run, one quant, no repeat seeds; position bands underpowered (n≈7 per band); no tools.

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| MRCR v2 8-needle score at ~131K | 0.8500 ±0.113, n=35 of 103, 0 errors | `MEASURED` | 2026-09-02 mrcr-v2-qwen38-27b-q6k, §3 Score | quotable |
| bimodality | 30/35 ≥ 0.90; 0 in 0.10–0.90; 5/35 < 0.10 | `MEASURED` | same, §3 distribution | quotable |
| prefill / decode at 131K vs bench | 294 vs 813 tok/s; 30.5 vs 45.9 tok/s | `MEASURED` | same, §3 Throughput | quotable; name the bench shape |
| prefix-reuse speed-up | 551.3 s → median 39.5 s; ~12–14× (14.0× incl. sample 1's ~70 s cold load, 13.6× vs the 40.5 s mean, ~12.2× for prefill caching alone) | `MEASURED` times; ratios `INFERRED` (from `results/results_128k_medium.csv` `elapsed_s`) | same, §3 Throughput (CORRECTED 2026-11-23) | quotable as "~12–14×" with the cold-load split |
| MTP draft acceptance | 94% (691/735) this run; 54.3% is an earlier measurement on the Qwen3.8 Q4_K_XL q8_0-KV llama-swap row, not this run | `MEASURED` | same, §3 Throughput row "MTP draft acceptance (this run)"; §2 setup (both CORRECTED 2026-11-23) | quotable: 94% for this run; 54.3% only with its label |
| VRAM | 29.54 GiB loaded; 30.42 GiB under 131K prefill | `MEASURED` | same, §3 VRAM | quotable (never the 29.06 GiB prediction) |
| published 128K scores | GPT-5.2 0.856; Gemini 3.1 Pro 0.849; Claude Sonnet 4.6 0.849; Gemma 4 31B 0.664 | `CLAIMED` (Tier 2 aggregators) | same, §4 Published scores (NOTE 2026-11-23: every source Tier 2, only GPT-5.2 labelled official; CORRECTED 2026-11-23: the Gemma row is not clean) | quotable as `CLAIMED` Tier 2 with the doc's caveats (cumulative up-to-128K vs pointwise deepest bucket; aggregator sources; Gemma row shares both) |

**Visuals** — No committed chart (digest 02). To make: a score histogram (bins at 0.10 and 0.90) from `campaigns/quality/2026-09-02-1437-mrcr-v2-qwen38-27b-q6k/results/results_128k_medium.csv`. No tool covers it: `bench/quality/mrcr/` holds only `run_local.py` and `download.sh`. Recommend adding a histogram step there (AN §4.4) instead of drawing it by hand (iron rule 6c). PNG export.

**Do not claim**
- Any context length other than ~131K, any needle count other than 8, run-to-run variance (single run at temp 1.0).
- "Ties Gemini 3.1 Pro / Sonnet 4.6": the CI spans 0.74–0.96 and the published rows are cumulative aggregates.
- "Clearly ahead of Gemma 4 31B": Gemma's 0.664 is the same cumulative aggregate; the doc now says this comparison is not clean (CORRECTED 2026-11-23: a note under the heading, a note on conclusion 3, and the meta takeaway reads "not a like-for-like subset"). The section heading still reads "The comparison that *is* clean": do not copy it.
- "Q6_K does not hurt long-context retrieval": only Q6_K ran; there is no Q4 or Q8 arm (the doc's conclusion 4 now reads "At Q6_K, long-context retrieval showed no visible break" and says the run cannot say what Q6_K costs).
- A lost-in-the-middle effect (or its absence): n≈7 per position band.
- Anything about tool-assisted MRCR; any build other than master `6fdd0ac`.

**Before writing**
- [x] MRCR doc: label 54.3% (setup check) vs 94% (this run); 12.5x → ~13.9x or explain; Gemma subset caveat; drop or scope conclusion 4; Qwen3.8 naming (AN §4.2 S7.1; §6.2 MRCR row) (done in the errata pass 2026-11-23: 54.3% labelled as an earlier Q4_K_XL measurement, 94% as this run's; speed-up reads ~12–14× with the cold-load split; Gemma row called not clean; conclusion 4 scoped to "no visible break at Q6_K", no higher-precision arm; Qwen3.8 naming is no error).
- [ ] Replace aggregator sources (DataLearner, LLM Stats, yage.ai, Vellum) with primary vendor pages where they exist, or keep the leaderboard as `CLAIMED` Tier-2 with the doc's caveat (iron rule 3; the doc's NOTE 2026-11-23 records that every source is Tier 2).
- [x] Record "35 of 103 by design, stride complete" in the doc (settles AN §6.5 MRCR sample; see result file) (done in the errata pass 2026-11-23: NOTE — the committed CSV has 35 rows, `row` 0 to 102 in steps of 3).
- [ ] State the build gap: engine recorded only as master `6fdd0ac` (no b-number), upstream MRCR commit not recorded (the doc's NOTE 2026-11-23).
- [ ] Optional upgrade to a curve: MRCR at 64K and 131K for Q6_K and Q4_K_XL, stride 3 (TOPIC-MAP T17 ideas) — to measure, `bench/quality/mrcr/`.
- [ ] Histogram via a `bench/quality/mrcr/` extension, then PNG (AN §4.4).

**Teaser angle:** the mean hides a step function: either perfect or the wrong instance, never half a passage.
**Forward link:** S7.3 (does the cost of quantization grow at this depth?).

---

## S7.2 — Quant fidelity on one card: Q6_K, IQ4R, and MXFP4 on both serving engines
**Tier:** A (the KLD count and label errata are handled; the IQ4R vs Q4_K_XL ranking sentence still waits for the per-stratum re-score, and the two open conflicts noted in the doc are not to be quoted) · **Sources:** C5 / T14 (T05) · **Publishing slot:** #9 · **Size:** long form ~120 lines, teaser ~1,500 chars
**Hook:** "Six MXFP4 builds of the same 27B, on two different engines, all sit at KL 0.056–0.066 from Q8_0. A radiance-native 4-bit file sits at 0.0079. The format sets the distance, not the engine."
**Thesis:** Teacher-forced KL against Q8_0 resolves what task scores cannot: UD-Q6_K is closest, IQ4R-L-V4 sits between Q6 and Q4_K_XL, every MXFP4 arm sits about 7–8x further whatever the engine; q8_0 KV and DFlash show no resolved cost, an int4 LM head does.

**Outline** (departs from C5: "every engine" becomes "both engines that serve MXFP4"; KL is framed as closeness in §1, not only in the limits; the q8_0 KV section shows both arms and the confound; the c vs q4kxl sentence waits on the per-stratum check)
1. **Why KL, and what it is not.** Task scores sit in a "silent zone" near the reference; KL measures closeness to Q8_0, not correctness (`CLAIMED`, arXiv 2606.19558, via 2026-11-09 27b-arms-kld §1, §10 item 8).
2. **Method you can check.** 128 calibration-v2 prompts × 32 positions = 4096 positions per arm, teacher-forced on a greedy Q8_0 continuation (llama.cpp b11448, f16 KV); paired differences, cluster bootstrap by prompt; positions rule drops 161 of 54,852 partial-UTF-8 positions (`MEASURED`, §7.2, §7.4). 12 arms plus 3 floor re-runs.
3. **Noise floors first.** llama.cpp re-run q8f 0.00176 [0.00072, 0.00327]; vLLM re-boot Δ +0.000004, 4083/4096 rows bit-identical; radiance re-boot bit-identical (`MEASURED`, §4).
4. **The ranking.** q6k 0.00448, c 0.00794, q4kxl 0.01636, each resolved above the q8f floor; c − q6k +0.0035 resolved (`MEASURED`, §1, §2).
5. **Format, not engine.** Six MXFP4 arms 0.056–0.066 on radiance and Sly; c − d −0.056, c lower on all 128 prompts; b − d0f not resolved (`MEASURED`, §1).
6. **What costs and what does not.** int4 LM head resolved (dfh − d0 −0.0045, ~7% of d0's distance, ratio `INFERRED`); DFlash not resolved; Sly 1.8.1 vs 1.11.0 not resolved; heretic e − d181 +0.0225 resolved, fine-tune and its quant together (`MEASURED`, §1). q8_0 KV: Q6 pair unresolved; Q4 pair +0.0009 resolved but the f16 arm is the further one, and ctx/slots also differ (`MEASURED`, §1).
7. **The bug the floors caught.** String-keyed scoring read the Q8_0 re-run floor at 0.1106; after `canon_tok`/`canon_top`, 0.00176 (`MEASURED`, §7.5).
8. **Limits.** Prompts 246–4681 tokens, 90 of 128 code; Q8_0 not BF16 as reference; our values ~2x Unsloth's (`INFERRED`; Unsloth `CLAIMED`, read off charts, §7.9); fp8 KV share of c and the MXFP4 arms unmeasured; MTP not measurable (accepted drafts carry no logprobs on b11448).

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| closest production arm | UD-Q6_K (q6k) 0.00448 [0.00295, 0.00628], top-1 98.97% | `MEASURED` | 2026-11-09 27b-arms-kld, §2 Scorecard | quotable |
| IQ4R-L-V4 between Q6 and Q4_K_XL | c 0.00794 [0.00554, 0.01070]; c − q6k +0.0035 [+0.0019, +0.0054] | `MEASURED` | same, §1, §2 | quotable |
| IQ4R-L-V4 closer than UD-Q4_K_XL | q4kxl 0.01636 [0.00948, 0.02505]; c − q4kxl −0.0084 [−0.0161, −0.0025], c lower in 71% of prompts | `MEASURED` | same, §1 | fix first (open per-stratum re-score; quant, engine and KV differ at once) |
| MXFP4 cluster, both engines | six arms 0.056–0.066; c − d −0.056 [−0.075, −0.040], 128/128 prompts; b − d0f −0.0032 [−0.0131, +0.0076] n.r. | `MEASURED`; "about 7–8x" `INFERRED` | same, §1 | quotable |
| q8_0 KV vs f16 KV | q6kf16 − q6k −0.00003 [−0.00031, +0.00031] n.r.; q4kxlf16 − q4kxl +0.0009 [+0.0002, +0.0018], f16 arm further | `MEASURED` | same, §1 | quotable only with both arms and the ctx/slot confound (AN §6.5) |
| int4 LM head / DFlash | dfh − d0 −0.0045 [−0.0058, −0.0032]; d − d0 +0.0031 [−0.0002, +0.0065] n.r. | `MEASURED` | same, §1 | quotable |
| scorer fix | q8f floor 0.1106 → 0.00176 | `MEASURED` | same, §7.5 | quotable |

**Visuals** — Existing, embedded by the source doc (Figure 1 checked by its caption; the other two judged by name, appendix not opened): `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/charts/kld-scorecard.svg` (hero: KL and top-1 disagreement per arm, floors hollow), `kld-effects.svg` (paired effects), `kld-typical-vs-mean.svg` (heavy tail and floors). Owner: `bench/perf/kld_charts.py --spec <campaign>/inputs/kld-charts.json`; re-render if any label changes with the errata. PNG export of the scorecard for LinkedIn.

**Do not claim**
- That KL ranks task quality: c and q4kxl may both be in the silent zone; the TS ladder shows no resolved quant difference (TOPIC-MAP T14).
- "Every engine": MXFP4 ran on radiance and Sly only; the llama.cpp arms are GGUF K-quants.
- Anything at depth: prompts ≤4681 tokens (`MEASURED`, raw local file, not committed, per §10 item 5).
- That the ranking holds per content kind or outside this TS/Python-heavy mix: not split by kind (§1).
- A pure engine effect: no cross-engine floor exists (§4, §10 item 6). A pure KV effect for fp8: unmeasured.
- Absolute comparability with Unsloth or `llama-perplexity` numbers (§7.3, §7.9).
- MTP's fidelity (not measurable); the batch's speed rows (pilot only; the 10k decode "rise" was a reply-length artifact, §9.2).

**Before writing**
- [x] KLD doc errata: "fifteen arms" → 12 + 3 floors (meta takeaway, heading and §1; the INDEX line follows the meta); 78/128 vs 77/87; IQ6R boot vs the `--tp 2` claim (§10 item 12); "6–9 GiB" vs "40–52%"; q6k boot peak quoted below the at-ready figure (AN §4.2 S7.2) (done in the errata pass 2026-11-23: meta, heading and §1 say 15 scored arms = 12 distinct + 3 floor re-runs (q8f, d0f, bf); the IQ6R pool share reads ≈35–52%, ≈0.7–1.0 sessions; a NOTE keeps q6k's boot peak 31001 MiB as recorded with true peak ≥31008 MiB `INFERRED`; 78/128 vs 77/87 and IQ6R boot vs `--tp 2` are now OPEN CONFLICT notes).
- [ ] Do not quote the two open conflicts (v1 stop count 78 of 128 vs 77 of 87; IQ6R single-card boot vs the card's `--tp 2`); if the article mentions v1 or IQ6R at all, state them as the doc's OPEN CONFLICT notes (2026-11-23) say.
- [ ] Open check: the no-GPU per-stratum re-score of the existing forced fetches named as a precondition in the private plan `2026-11-13-1220-27b-kld-next-tests-plan.md` — run it, or consciously skip it and keep the c vs q4kxl sentence scoped to "this mix" (AN §4.2).
- [ ] Frame KL as closeness in the first screen, not only in the limits (AN §3.7).
- [ ] State the q8_0 KV result as both arms plus the ctx/slot confound (AN §6.5).
- [ ] PNG export of `kld-scorecard` (AN §6.1).

**Teaser angle:** the format, not the engine: six MXFP4 builds on two engines land in one band, 7–8x further than a native 4-bit file.
**Forward link:** S7.1 (what one quant does at 131K); S7.3 (does the distance grow with depth?).

---

## S7.3 — Does quant cost grow with context?
**Tier:** C (writing M, measurement L, tool work first) · **Sources:** new; T14, T05, TOPIC-MAP §5 "KL at depth" · **Publishing slot:** after the first ten (second to last) · **Size:** long form ~100 lines, teaser ~1,400 chars
**Hook (if the result exists):** "Every KL number we published was measured on prompts under 4,700 tokens. Agents run at 32K–160K. So we measured the same arms at 32K, 64K and 100K." The next sentence depends on the result.
**Thesis:** Every KL number so far is short-context; whether quant and KV cost grow with position, and whether the ranking holds per content type, is the result this article reports.

**Outline** (written around the result that would exist; every depth cell is `to measure`)
1. **The gap.** Prompts 246–4681 tokens, median 982; 90 of 128 prompts are code (`MEASURED`, 2026-11-09 27b-arms-kld §7.2, §1; prompt lengths from a raw local file, not committed). "Nothing here should be extrapolated to depth" (§10 item 5).
2. **Why it might grow.** External: fp8 KV needle at 128k fell 91% → 13% on Hopper FA3 before a two-level accumulation fix, 89% after; ROCm/Triton not covered (`CLAIMED`, vLLM blog, Tier 1 vendor, via 2026-10-31 kv-cache-quantization-long-context §Evidence); community q4_0 KV KLD "long documents" 0.581 (`CLAIMED`, Tier 2, same doc). Ours: the RedHat MXFP4 checkpoint ships a static per-tensor fp8 KV scheme (`MEASURED`, `config.json`, same doc). Task-score hint on the older checkpoint: lru-cache 78 → 47 under q8_0 at 128k, Qwen3.6-27B, reps=2 (`MEASURED`, 2026-07-13 27b-quality-at-depth-detailed, via TOPIC-MAP T05).
3. **Method changes.** Long-prompt forced KL (tool gap); a reference that fits at 100k on 32 GB (not checked; `INFERRED` design need), bridged to Q8_0 at a depth where both fit; per-stratum scoring; floors re-measured at depth.
4. **Floors at depth.** to measure: q8f-equivalent re-run at 32k/64k/100k.
5. **The ranking at depth.** to measure: Q6_K, Q4_K_XL, IQ4R-L-V4 and one MXFP4 arm (TOPIC-MAP T14 ideas) at 32k/64k/100k; slope of KL vs position per arm.
6. **KV type at depth.** to measure: q8_0 vs f16 on the same weights at 32k+ (TOPIC-MAP T05 ideas); fp8 vs higher-precision KV on radiance only if a KV-dtype switch exists (`INFERRED`).
7. **Per content type.** to measure: code vs prose vs chat, with the short-context ranking re-scored per stratum as the baseline.
8. **What we have not proven.** Whatever depth, arms and strata the run did not cover; KL still is not task quality.

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| short-context baseline, Q6 / IQ4R / Q4_K_XL | 0.00448 / 0.00794 / 0.01636 | `MEASURED` | 2026-11-09 27b-arms-kld, §2 | quotable (baseline) |
| short-context q8_0 KV cost | Q6 pair n.r.; Q4 pair +0.0009, f16 further | `MEASURED` | same, §1 | quotable with the confound |
| prompt length of every KL number | 246–4681 tokens, median 982 | `MEASURED` (raw local file, not committed) | same, §7.2 | quotable as the doc tags it |
| fp8 KV needle collapse at 128k (Hopper, before fix) | 91% → 13%, 89% after | `CLAIMED` | 2026-10-31 kv-cache-quantization-long-context, §Evidence | quotable as external context; not our hardware |
| floor at 32k / 64k / 100k | — | — | — | to measure (AN §4.3 S7.3 run) |
| KL per arm at 32k / 64k / 100k | — | — | — | to measure (same run) |
| per-stratum ranking (short and deep) | — | — | — | to measure (per-stratum scoring; short-context re-score first) |

**Visuals** — None until run. Then `bench/perf/kld_charts.py` owns the scorecard and effects charts per depth; a KL-vs-depth line chart per arm is not something it emits today (judged from its listed outputs) — extend it rather than hand-draw (iron rule 6c). PNG export.

**Do not claim**
- Any growth or non-growth before the run; nothing extrapolated beyond the deepest measured position (iron rule 16 applies to a KL-vs-depth fit as well).
- A bridged reference as if it were Q8_0: quote the bridge measurement beside every bridged number.
- External fp8 KV results as ours: Hopper/Blackwell only, ROCm not covered.
- The Qwen3.6-27B lru-cache tail as a Qwen3.8-27B result; that doc's §8 now advises q8 at 128k only after validating stateful/parser tasks, in line with §9 (CORRECTED 2026-11-23).

**Kill condition:** the article dies if (a) the KLD tool cannot fetch forced logprobs at 64k+ on all three engines, so arms are not comparable, or (b) the floors at depth grow until no arm difference is resolved. A clean null (KL flat with depth, ranking unchanged) does not kill the finding but shrinks it to an update section of S7.2.

**Before writing**
- [ ] Tool work: long-prompt support in the KLD tool (`bench/perf/kld_probe.py`; AN §4.4, TOPIC-MAP §5 "KL at depth").
- [ ] Run: KL at 32k/64k/100k positions on a prompt subset, per-stratum scoring, llama.cpp + radiance + Sly, Qwen3.8-27B arms, scaffolded via `/benchmark-new-campaign`, written up via `/benchmark-results`; plan by file: `2026-11-13-1220-27b-kld-next-tests-plan.md` (AN §4.3 S7.3).
- [ ] S7.2's per-stratum re-score first, so S7.3 has a short-context per-stratum baseline (AN §4.2).
- [ ] `stack/gpu/gpu_exclusive.sh` before every boot; VRAM sampled, never calculated (iron rules 7, 14).

**Teaser angle:** we measured fidelity where agents actually live, past 32K, instead of assuming the short-prompt number holds.
**Forward link:** S2.3 (the f16 vs q8_0 speed curve, the other half of the KV decision); S6.3 (what to run today).
