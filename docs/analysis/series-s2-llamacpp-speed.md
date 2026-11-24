# Series S2 — llama.cpp speed: article skeletons
**Updated 2026-11-23** after the errata pass on the source reports (CANDIDATES §4 tags; markers dated 2026-11-23 in the reports).
**Date:** 2026-11-23. **Plan:** `2026-11-23-0830-article-series-analysis.md` §3.2 (tiers, errata and measurements are defined there). Every number below is copied with its tag from `docs/articles/CANDIDATES.md`, `docs/articles/TOPIC-MAP.md`, the plan, or the named section of the source report, which was opened to confirm it; doc labels are `YYYY-MM-DD slug`.

## Series card
- **Reader:** llama.cpp operators, RDNA4 first; anyone who reads a "tok/s" figure and wants to know what it costs per agent turn.
- **Arc:** July's sweep crowned Vulkan + MTP. The next four months qualified that: "slow prefill" was a small-prompt artifact and prefix reuse decides latency (S2.1); a sampler setting that changes no token costs decode (S2.2); the q8_0 KV verdict moved with the build (S2.3); the backend answer is not stable across builds (S2.4). Settled findings first, moving ones last.
- **Reading order vs publishing order:** read S2.1 → S2.4. Publish S2.1 at slot #2, S2.2 at slot #8 (earlier, at slot 3 or 4, once its confirm pair is in `results/`), and S2.3 and S2.4 after the first ten, in that order (AN §5).
- **Link chain:** S1.1 (setup) → S2.1 → S2.2 → S2.3 → S2.4 → S6.3. S2.1 also links to S4.3 (the per-engine prefix-reuse verdict). The published `2026-07-16-27b-coding-model-on-one-amd-card` is the historical opener; link to it only once S3.0 has added its correction note (AN §6.3).
- **Every post repeats:** the llama.cpp build *with commit* (b9950-961e4b26a, b10909 a2878d3, b11448) and the build's age at publication; the backend as the binary loads it (Vulkan/RADV + Mesa version, or ROCm/HIP + the runtime the build resolves, not the one installed); `-ub`/`-b`/`-fa`; KV type; MTP on/off and `--spec-draft-n-max`; ctx; model checkpoint and quant exactly as the doc names it; "cold" or "warm" on every prefill/TTFT figure; synthetic llama-bench vs served request; reps; host CPU (Ryzen 5 3600, which matters for S2.2's host cost); power cap if one was set (AN §6.1).

---

## S2.1 — Prefix reuse, not raw prefill, decides agentic latency
**Tier:** A · **Sources:** C2 / T08 · **Publishing slot:** #2 · **Size:** long form ~110 lines, teaser ~1,500 chars
**Hook:** "Our 27B 'prefilled at 200 tok/s'. It didn't: that was a fixed per-request floor on 51–99-token prompts. The number that decides an agent turn is a different one: a warm 32K prefix reached first token in 3.1 s, against 42.7 s cold."
**Thesis:** A cold prefill at agentic depth measures a request shape that rarely occurs. With a warm prefix a 32K turn costs seconds, so the risk is the engines and settings where the cache silently is not there.

**Outline** (departs from C2's outline in one way: the measured limits get their own section, and no engine is named the warm-TTFT winner)
1. **The artifact.** Tiny prompts made prefill look 3–4x slower: `prefill = prompt_tokens / ttft`, and a ~0.25–0.66 s fixed floor dominated. Evidence: "~200 tok/s" on 51–99-token prompts vs 830.8 / 756.3 / 666.1 tok/s cold at 8K / 32K / 64K (`MEASURED`, 2026-07-13 27b-serving-substrate §Results, §Consequences 1).
2. **Cold vs warm on llama.cpp.** 32K TTFT 42.66 s cold → 3.12 s warm (13.7x); explicit cache-reuse flags change nothing, 3.11 s (`MEASURED`, reps 3–4, 2026-07-13 27b-serving-substrate). Say in the text that this warm probe resent an identical prompt.
3. **"Similar" is as good as identical.** One shared ~32k body with ~25 changed tail tokens: partial hits equal full hits on both engines, llama.cpp 3.341 vs 3.357 s, radiance 2.526 vs 2.428 s; cold 38.167 / 44.312 s (`MEASURED`, 2026-09-12 vllm-radiance-r9700-evaluation, finding 23). Quote only these prefix rows and finding 17 (17.4x); name no warm-TTFT winner.
4. **Same lever on a GDN hybrid in vLLM.** Turn-8 TTFT 15.1 s for 15,084 new tokens vs 90.2 s for a cold 135,689-token prompt (`MEASURED`, 2026-10-22 vllm-sly-mxfp4-depth §Consequences 3); label it an illustration (not size-matched; Sly 1.6.0, before the kernarg fix). A 9-turn conversation to 131k: 108.3 s vs 184.8 s baseline, 86% of it prefill (`MEASURED`, 2026-10-22 vllm-sly-mxfp4-dflash).
5. **What reuse buys a long benchmark.** MRCR at 131K: sample 1 551 s (132,997 tokens prefilled), later samples median 39.5 s with 2,052 tokens prefilled (`MEASURED`, 2026-09-02 mrcr-v2-qwen38-27b-q6k); the doc now gives "a ~12–14× speedup": 551.3 / 39.5 = 14.0× including sample 1's ~70 s cold load, 13.6× against the 40.5 s mean, ~12.2× for prefill caching alone (`INFERRED`, §3 Throughput, CORRECTED 2026-11-23).
6. **Where the cache is not there.** hipfire with two agents: a 400-char follow-up took 52.4 s, same as cold (`MEASURED`, 2026-09-10 hipfire-final-analysis §3.6). With a DFlash drafter, cached prefix alignment coarsens 64 → 880 tokens and the KV pool shrinks 20% (`MEASURED`, 2026-10-22 vllm-sly-mxfp4-dflash). Identical inputs measure the cache, not the engine: an early sweep read 18.5 tok/s from the prefix cache (digest 03 lesson 4, from 2026-09-10 hipfire-bench-baseline).
7. **How to benchmark it.** A growing multi-turn probe with prior turns cached, not a cold one-shot (iron rule 17); without `PREFIX_MODE=unique` a repeat read prefill 2.4x high (`MEASURED` per `docs/guides/GUIDE.md` §Measurement rules).
8. **What we have not measured.** A llama.cpp turn that *appends* 1–20k new tokens to a cached prefix; two agents sharing one llama.cpp server. The arms-speed campaign (S4.3) adds the per-engine verdict.

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| real cold prefill vs depth (Qwen3.6-27B Q4_K_M, b9950 Vulkan, f16, no MTP) | 830.8 / 756.3 / 666.1 tok/s at 8K / 32K / 64K | `MEASURED` | 2026-07-13 27b-serving-substrate, §Results | quotable (3 depths: below iron rule 16's ≥4, no exponent) |
| warm vs cold 32K TTFT, llama.cpp (identical prompt) | 42.66 s → 3.12 s, 13.7x | `MEASURED` | 2026-07-13 27b-serving-substrate, §Results / §Consequences 2 | quotable |
| partial (~25 changed tail tokens) ≈ full hit | llama.cpp 3.341 vs 3.357 s; radiance 2.526 vs 2.428 s; cold 38.167 / 44.312 s | `MEASURED` | 2026-09-12 vllm-radiance-r9700-evaluation, finding 23 | quotable; no winner (findings 19 vs 23 disagree) |
| radiance warm prefix, byte-identical 32,294-token prompt | 43.93 s → 2.53 s, 17.4x | `MEASURED` | same doc, finding 17 | quotable |
| Sly growing conversation, turn 8 | 15.1 s for 15,084 new tokens vs 90.2 s cold for 135,689 | `MEASURED` | 2026-10-22 vllm-sly-mxfp4-depth, §Consequences 3 | quotable as illustration (not size-matched) |
| MRCR per-sample time after the first | 551 s → median 39.5 s; ~12–14× (14.0× incl. sample 1's ~70 s cold load; 13.6× vs the 40.5 s mean; ~12.2× for prefill caching alone) | `MEASURED`; ratios `INFERRED` | 2026-09-02 mrcr-v2-qwen38-27b-q6k, §3 Throughput (CORRECTED 2026-11-23) | quotable; say which ratio and whether the cold load is in it |
| hipfire, two agents alternating | 52.4 s per follow-up, same as cold | `MEASURED` | 2026-09-10 hipfire-final-analysis, §3.6 | quotable; pin hipfire 0.3.0-beta |

**Visuals** — Existing (fit judged by name; no SVG opened): `campaigns/perf/2026-10-22-1324-vllm-sly-mxfp4-depth/results/charts/conv_ttft.svg` and `conv_prefill_new.svg` (same names in `…/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/charts/`). To make: the hero chart, llama.cpp cold vs warm TTFT at 32K plus the 8K/32K/64K cold curve, from `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl`. `bench/core/report.py` emits no cold-vs-warm chart (its `conv_*` charts need a conversation probe): no tool covers it because the 0733 probes are single cold/warm requests; recommend adding a cold-vs-warm pair chart to `report.py` (iron rule 6c) rather than drawing it by hand. PNG export for LinkedIn.

**Do not claim**
- That appending thousands of tokens to a cached prefix is cheap on llama.cpp: unmeasured (the 0733 warm probe is identical; 1055 changes ~25 tokens).
- Any engine as the warm-TTFT winner (1055 findings 19 and 23 disagree; 1055 carries eleven internal conflicts).
- The 13.7x / 17.4x / 15.1-vs-90.2 s figures as one comparison: different engines, models, builds and request sizes.
- That the llama.cpp numbers hold on b11448 or on Qwen3.8-27B: they are b9950 and Qwen3.6-27B.
- That two agents sharing one llama.cpp or vLLM server keep their cache: only hipfire was measured.

**Before writing**
- [x] Quote MRCR as ~13.9x (`INFERRED`, 551 / 39.5), or fix the MRCR doc first (AN §4.1 S2.1 row; §6.2 MRCR row) (done in the errata pass 2026-11-23: the doc says "a ~12–14× speedup", 14.0× with the ~70 s cold load, ~12.2× for prefill caching alone, `INFERRED`).
- [ ] Quote only 1055's prefix rows (findings 17, 23) and no warm-TTFT winner (AN §6.2, 1055 row).
- [ ] State the ~25-token changed tail and the identical-prompt 0733 probe (AN §3.2 S2.1 "missing").
- [ ] Say Sly 1.6.0 ran before the kernarg fix; fine for TTFT (CANDIDATES C2 gaps).
- [ ] Make the cold-vs-warm chart via a `report.py` extension, plus PNG (AN §6.4).

**Teaser angle:** the "slow prefill" that was a measurement floor, and the 13.7x that a stable prefix buys.
**Forward link:** S2.2 (a setting that changes no token still costs decode); later S4.3 for the per-engine reuse verdict.

---

## S2.2 — A sampler setting that changes no tokens still costs 29% of decode
**Tier:** C (small) · **Sources:** C1 / T04 · **Publishing slot:** #8 (to #3–4 the day the b11448 pair is committed) · **Size:** long form ~110 lines, teaser ~1,500 chars
**Hook:** "`presence_penalty 0.01` is too small to change a single token. On our MoE it changed none — same reply hash, same accepted drafts — and decode fell from 161.1 to 115.1 tok/s."
**Thesis:** Switching on any penalty sampler adds a fixed host cost per token, which hurts most on the fastest (MTP) step; the two obvious draft knobs, p_min and n_max, trade speed for nothing.

**Outline** (C1's outline, with the b11448 confirm as section 2 and acceptance quoted from the sampler-tax doc only)
1. **The anomaly.** 35B-A3B, MTP on: pp 0.0 161.1 tok/s vs pp 0.01 115.1 (−28.6%), reply sha1 `30303b0c79da` and draft 585 / 404 (69.06%) identical, replicated in repB (`MEASURED`, b9950, 2026-07-16 mtp-sampler-tax §Summary). `min_p 0.05`, equally inert on output, costs nothing (161.2).
2. **Does it hold today?** To be measured: the same pair on b11448 (AN §4.3 row S2.2). This section decides whether the piece is a current finding or history.
3. **One constant, three architectures.** Host Δ +1.97 (27B dense, MTP on), +2.07 (35B, MTP off), +1.95 ms/tok (35B, MTP on); damage −7.9% / −16.8% / −28.6% (`MEASURED`, same doc §Summary). Amdahl: MTP only makes the step short (6.21 ms), so the same ~2 ms is a bigger share.
4. **What the counters say and do not say.** Server CPU 0.64–0.69 of 12 threads; GPU busy 93.4% vs 80.6%; sclk 3162 → 2084 MHz; power 220 → 146 W (`MEASURED`, §GPU counters). Not CPU-bound: serial host work on the critical path. The vocabulary-scan explanation is `INFERRED` (not profiled).
5. **It does not grow with depth.** At ~132.9k, byte-identical pairs: MTP off +1.37 / +1.29, MTP on n-max 3 +1.94 / +1.69 ms/tok, acceptance unchanged (`MEASURED`, n=2, one prompt, §Depth confirm).
6. **The two draft knobs.** p_min 0 / 0.5 / 0.9 / 0.99 → decode 159.9 / 146.9 / 125.9 / 106.5 tok/s, acceptance 69 / 82 / 99 / 100% (`MEASURED`, 35B, seed 42, 2026-07-16 spec-draft-p-min-mtp); default 0.0f on b9950 (`CLAIMED`, source reading). n-max 1/2/3/4/6/8 → 134.7/155.0/159.6/151.6/128.9/80.2 tok/s vs MTP off 107.6 (`MEASURED`, n=1). Second build: 3 → 5 drafts cost −11.4% (depth 0) / −19.6% (16384) on b10909, n=3 (`MEASURED`, 2026-09-11 benchy-ideas-27b §Consequences 1).
7. **What to set.** Penalties 0, default n-max, the vendor coding sampler; the quality side agrees: general preset 62.1 TS vs coding recipe 77.5, t=−3.41 (`MEASURED`, 2026-07-14 hardest-tasks-27b-vs-35b §Axis 3). MTP is not output-preserving: seed 42 MTP off `e40c532d` vs on `30303b0c` (`MEASURED`).

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| pp 0.01 tax, 35B-A3B MTP on, identical reply | 161.1 → 115.1 tok/s, −28.6% | `MEASURED` | 2026-07-16 mtp-sampler-tax, §Summary | quotable as a b9950 result; as the current headline: to measure (the b11448 pair, next row) |
| same pair on b11448 | — | — | new campaign | to measure (AN §4.3 row S2.2) |
| host cost per token | +1.97 / +2.07 / +1.95 ms/tok | `MEASURED` | 2026-07-16 mtp-sampler-tax, §Summary | quotable; Ryzen 5 3600 + b9950 |
| depth confirm at ~132.9k | +1.37/+1.29 (MTP off), +1.94/+1.69 ms/tok (MTP on) | `MEASURED` | same doc, §Depth confirm | quotable; n=2, one prompt |
| p_min sweep | 159.9 / 146.9 / 125.9 / 106.5 tok/s | `MEASURED` | `campaigns/perf/2026-07-16-0927-mtp-sampler-tax/results/2026-07-16-1111-spec-draft-pmin-mtp/analysis.md` (also in the ERRATUM table of 2026-07-16 spec-draft-p-min-mtp, a research doc) | quotable; seed 42, scouting |
| n-max 8 worse than MTP off | 80.2 vs 107.6 tok/s | `MEASURED` | 2026-07-16 mtp-sampler-tax, §n-max | quotable; n=1, ctx 4096 |
| acceptance under pp 1.5 | 83 → 66 (sampler-tax depth confirm, seed r1; r2 64 → 47, n=2) vs 81.5 → 77.4 (hardest-tasks `t10` vs `qwen-gen`, n=15 replies each, ~132.9k) | `MEASURED` | sampler-tax §Depth confirm; hardest-tasks finding 4 and §penalty tax | quotable with the open conflict stated (hardest-tasks OPEN CONFLICT, noted 2026-11-23: both measured, different conditions, a pp 0 vs 1.5 rerun with more seeds would settle it) |

**Visuals** — Existing: none named for the tax, p_min or n-max (digest 02). `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/charts/throughput.svg` may hold the campaign's penalty decode pair (name only, not opened). To make: one bar group, decode and host ms/tok for pp 0 vs 0.01 across the three configs, plus the b11448 pair. Owner: `bench/core/report.py` on the new campaign if the probe goes through `capture_engine.py`; the 0927 campaign has no top-level `results.jsonl`, so its July bars need a check that `report.py` can read its per-run dirs before anyone draws them by hand. PNG export.

**Do not claim**
- That the ~2 ms is a property of llama.cpp in general: it is Ryzen 5 3600 + b9950 until the b11448 pair exists, and it should shrink on a faster host CPU (`INFERRED` in the source).
- Any magnitude transferring to the 133k campaign cells: the probe is ctx 4096, ~24-token prompt, n=1 on most cells; say "scouting".
- That presence_penalty "breaks MTP acceptance": refuted by the same doc.
- The hardest-tasks "Δ host CPU" column as a step-time difference: it is the separately measured host CPU time per token; the step-time differences are +1.46 / +1.88 / +2.48 ms/tok (hardest-tasks, CORRECTED 2026-11-23).
- That p_min reduces run-to-run variation: 6/6 distinct replies at every p_min (`MEASURED`).

**Before writing**
- [ ] Run the confirm pair: pp 0 vs 0.01, MTP on, byte-identical reply check, llama.cpp Vulkan b11448, Qwen3.6-35B-A3B Q4_K_M (model choice `INFERRED`; AN §4.3 row S2.2). Check first that `capture_engine.py probe` can set `presence_penalty` and record reply sha1 and draft counts; the 0927 doc was hand-driven and names a tool gap.
- [ ] Name the acceptance source (sampler-tax, not hardest-tasks) (AN §6.2, hardest-tasks row; CANDIDATES C1 gaps).
- [ ] State the open acceptance conflict under pp 1.5: 83 → 66 (sampler-tax probe, n=2) vs 81.5 → 77.4 (hardest-tasks cells, n=15) (hardest-tasks OPEN CONFLICT, noted 2026-11-23, finding 4).
- [ ] `gpu_exclusive.sh` before the boot; `/unload` llama-swap after (iron rule 14).
- **Kill outcome:** on b11448 the pp 0.01 pair is not byte-identical (the isolation fails), or the tax falls below the ≤5% rule. Then the piece becomes a short "fixed upstream / history" note inside S2.3, not a post.

**Teaser angle:** a no-op setting, identical output hash, 29% slower: Amdahl's law on a fast step.
**Forward link:** S2.3 (another "free" setting whose cost depends on depth and build).

---

## S2.3 — q8_0 KV: free in quality, not in speed, and the answer moved with the build
**Tier:** C · **Sources:** C12 / T05 (T06, T14) · **Publishing slot:** after the first ten (before S2.4) · **Size:** long form ~115 lines, teaser ~1,500 chars
**Hook:** "The same q8_0 KV cache that shows no measurable KL cost at Q6 cut our MoE's prefill by 39.8% at 200K tokens — on a July build. Two months later, on a dense 27B and a newer build, it tied f16 up to 18.4k tokens. Which one is true today?"
**Thesis:** Every quality measurement says 8-bit KV costs nothing resolvable on average; the July prefill penalty may be gone on current builds, and only a ≥4-depth curve on b11448 can say.

**Outline** (written around the b11448 curve that would exist; departs from C12 by leading with the new curve and moving the July rows to history)
1. **The question, and the ≤5% rule.** What a KV choice buys (VRAM, window) and what it may cost; the rule the repo uses to decide.
2. **Quality: no resolvable average cost.** Qwen3.8-27B UD-Q6_K q6kf16 − q6k −0.00003 [−0.00031, +0.00031], not resolved; UD-Q4_K_XL q4kxlf16 − q4kxl +0.0009 [+0.0002, +0.0018], resolved with f16 the *further* arm (`MEASURED`, 2026-11-09 27b-arms-kld §1 / §KV row). TS: Q5_K_M f16 74.3 vs q8_0 76.5, within noise (`MEASURED`, 2026-07-14 hardest-tasks-27b-vs-35b §Axis 1). The tail: lru-cache 78 → 47, jackrong expr-eval 58 → 23 under q8_0 at 128k, reps=2 (`MEASURED`, Qwen3.6-27B, 2026-07-13 27b-quality-at-depth-detailed).
3. **Speed in July (b9950).** 27B −11.8% prefill at 32K, −19.1% at 64K, decode tie (`MEASURED`, 2026-07-13 27b-serving-substrate §KV decision); 35B Vulkan −29.66% at 32768 synthetic (`MEASURED`, 2026-07-11 sweep-35b-rocm-vs-vulkan); 35B at 200K −39.8% prefill, −21.7% decode, TTFT 171.7 → 285.5 s (`MEASURED`, one point, 2026-07-11 deep-context-35b §KV decision).
4. **The exponent view.** llama.cpp f16 −0.294 vs q8_0 −0.499 prefill decay (`MEASURED`, 4 depths 18k–73k, 2026-09-10 hipfire-final-analysis §3.2).
5. **September (b10909): a tie to 18.4k.** Prefill tie, decode −1.5% / −3.7%, 4799 MiB less at load (`MEASURED`, 2026-09-11 benchy-ideas-27b §Consequences 4). That doc flags its own disagreement with §4's curve at 18k as OPEN.
6. **Today (b11448): the curve.** To be measured: f16 vs q8_0 at 8k/32k/64k/128k/160k, reps 3, MTP on, prefill and decode exponents with R² and fit range (AN §4.3 row S2.3).
7. **When q8_0 is still right.** VRAM-bound models: Gemma-4-31B f16 @163840 spills (32272 MiB + 2529 MiB GTT), q8_0 fits at 26872 MiB (`MEASURED` per CLAUDE.md; cite the campaign row before quoting).
8. **Rule for readers.** Decide KV per build and depth with the ≤5% rule; re-measure after every promotion.

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| KV cost in KL, Qwen3.8-27B | Q6: −0.00003 [−0.00031, +0.00031] n.r.; Q4_K_XL: +0.0009 [+0.0002, +0.0018], f16 further | `MEASURED` | 2026-11-09 27b-arms-kld, §1 Summary | quotable; quote both arms (AN §6.5); f16 arms also changed ctx/slots |
| per-task tail at 128k (Qwen3.6-27B) | lru-cache 78 → 47 (un; jr 66 → 45); expr-eval 58 → 23 (jr), reps=2 | `MEASURED` | 2026-07-13 27b-quality-at-depth-detailed, §3.3 | quotable (§8 now says "Prefer q8 at 128k for headroom, but only after validating stateful/parser tasks", CORRECTED 2026-11-23) |
| 35B prefill/decode penalty at 200K, b9950 | −39.8% / −21.7%; TTFT 171.7 → 285.5 s | `MEASURED` | 2026-07-11 deep-context-35b, §KV decision | quotable as history; one point |
| 27B prefill penalty, b9950 | −11.8% at 32K, −19.1% at 64K | `MEASURED` | 2026-07-13 27b-serving-substrate, §KV decision | quotable as history (2 depths: below iron rule 16's ≥4, no exponent) |
| decay exponents, f16 vs q8_0 | −0.294 vs −0.499, 4 depths 18k–73k | `MEASURED` | 2026-09-10 hipfire-final-analysis, §3.2 | quotable; state that doc's llama.cpp build |
| b10909 tie | prefill tie to 18.4k; decode −1.5/−3.7%; −4799 MiB | `MEASURED` | 2026-09-11 benchy-ideas-27b, §Consequences 4 | quotable; one depth pair (0, 16384) |
| f16 vs q8_0 curve on b11448 | — | — | new campaign | to measure (AN §4.3 row S2.3) |

**Visuals** — Existing (by name): `campaigns/quality/2026-07-13-1657-27b-quality-at-depth/results/charts/detailed/d5_kv_by_task.svg` (KV effect per task; embedded in the detailed doc); `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/charts/kld-effects.svg` (paired effects; may include the KV rows, name only). No speed chart exists in any cited campaign. To make: the hero chart, prefill and decode vs depth, f16 vs q8_0 on log-log axes, from the new campaign via `bench/core/report.py` (`depth_prefill.svg`, `depth_decode.svg`). PNG export.

**Do not claim**
- That q8_0 is free in speed on current builds: the only current-ish point is b10909 at ≤18.4k.
- That q8_0 is free in quality at depth: every KL figure is short-context (S7.3 is the depth question), and the 128k per-task tail is reps=2 on Qwen3.6-27B.
- The MRCR "q8_0 collapses MTP acceptance to ~0.7% on Qwen3.6": it has no row.
- A depth projection past the deepest measured point without `INFERRED` and the fit range (iron rule 16).
- That the July and September numbers are one curve: different models (Qwen3.6-35B-A3B, Qwen3.6-27B, Qwen3.8-27B), builds and depths.

**Before writing**
- [ ] Run the curve: Qwen3.8-27B UD-Q4_K_XL, Vulkan b11448, f16 vs q8_0, 8k/32k/64k/128k/160k, reps 3, MTP on, via `gen_campaign.py` throughput kind; ~3–4 h GPU (`INFERRED`, AN §4.3, §4.1 table).
- [x] Resolve the detailed doc's §8 vs §9 conflict before quoting the tail (AN §6.2, detailed-doc row) (done in the errata pass 2026-11-23: §8 conditions q8 at 128k on validating stateful/parser tasks, in line with §9 item 3).
- [ ] Cite the Gemma spill from its campaign row, not CLAUDE.md (CANDIDATES C12 §5).
- **Kill outcome:** the b11448 curve is too noisy to fit (benchy's own baseline repeat moved prefill +9.5%), or prefill noise exceeds the f16–q8_0 gap at every depth. Then the article is a history section of S2.4. If the July penalty persists unchanged, keep the piece but retitle: the answer did *not* move.

**Teaser angle:** one cache setting, two verdicts two months apart; quality says free, speed says "depends on build".
**Forward link:** S2.4 (the backend choice moves with the build too).

---

## S2.4 — Vulkan or ROCm on RDNA4? It depends on model, build and depth
**Tier:** C (L) · **Sources:** C14 / T02, T01, T03, T13 · **Publishing slot:** after the first ten (after S2.3) · **Size:** long form ~125 lines plus decision table, teaser ~1,600 chars
**Hook:** "Two ROCm builds of llama.cpp differ by 40% in prefill at 30K tokens, while Vulkan moved 4% (b10375 → b10909 ROCm, b10655 → b10909 Vulkan, r=3). On this card, 'which backend is faster' has had three answers in four months."
**Thesis:** There is no stable backend answer on this card: pin the build in every number and re-measure per model.

**Outline** (written around the same-commit curve that would exist; departs from C14 by making the new curve the spine and demoting the July rows to history)
1. **July: Vulkan wins, but depth flips prefill.** One binary pair, Qwen3.6-35B-A3B: pp8192 depth 0 ROCm 3880 vs Vulkan 3381; depth 32768 Vulkan 2166 vs ROCm 1412; decode 115.0 vs 75.2 (`MEASURED`, synthetic llama-bench, reps 3, 2026-07-11 sweep-35b-rocm-vs-vulkan §Cross-backend). Per-backend optimum: ROCm `-ub 4096`, Vulkan `-ub 2048`; `-fa on` +9.1% / +5.6% (`MEASURED`, same doc).
2. **Build drift: +40% between two ROCm builds.** b10375-rocm → b10909-rocm, Qwen3.8-27B Q4_K_XL, q8_0 KV: pp at 30720 489.6 → 686.2 (+40.2%); Vulkan b10655 → b10909 736.5 → 765.7 (+4.0%); Vulkan still ahead at that depth, 765.7 vs 686.2, decode 28.4 vs 25.3 (`MEASURED`, r=3, 2026-09-11 15:37 llamacpp-b10909-build-check §Results per depth; the 17:16 doc of the same name is r=1). Its 4-depth fit over 4096–30720: ROCm prefill exponent −0.315 (R² 0.95) → −0.210 (R² 0.80).
3. **Patches are per backend.** stew675: ROCm +14.4% to +20.1% prefill, Vulkan −0.0 to −3.1% and −11.9% at 32768; decode ±1.5% (`MEASURED`, REPS=1, 2026-09-15 stew675-buildcmp). The stock arms were different commits (b10969 Vulkan, b10909 ROCm; patch on fork point 790cf51aa), so say "patched vs that stock build", not "the patch".
4. **When the driver chooses.** Gemma-4-31B device-lost on RADV at ~65.5k (ctx 163840) / ~24.5k (ctx 140000); ROCm completes, 56.6% TS n=1, decode 11.6 tok/s (`MEASURED`, 2026-07-19 ornith-vs-gemma). Not re-tested on Mesa 26.2.4.
5. **Check what a binary actually loads.** Both ROCm builds resolve core-10.0 although ROCm 10.1 is active (`MEASURED`, 2026-10-07 rocm-10.1-vs-10.0-7.13); one ROCm build carried three names (b9949-rocm / b1295 / b9950). The July "ROCm ~92x slower" came from a killed probe (~8.1 vs 756 tok/s, 2026-07-13 27b-serving-substrate) and did not hold (2026-07-19 ornith-vs-gemma: ROCm prefill ~650 → 200 tok/s): quote both or neither.
6. **Today: same commit, both backends, ≥4 depths.** To be measured: b11448 Vulkan vs b11448 ROCm (stock) vs stew675 ROCm, Qwen3.8-27B Q4_K_XL (dense) and Qwen3.6-35B-A3B (MoE), 8k/32k/64k/128k, reps 3, prefill and decode exponents (AN §4.3 row S2.4). Tests the `CLAIMED` rule "ROCm is stronger for dense models above ~20B" (2026-07-10 rdna4-llamacpp-ollama-backend-tuning).
7. **How-to: tuning on the current build.** A `sweep.py` re-sweep on b11448 sharing the nights (AN §3.8, T01).
8. **Decision table and re-measure checklist.** Per model × depth band × workload; plus "after every build promotion, driver or Mesa change, re-run X" (T13 sidebar once the CASK log is committed).

**Key numbers**
| claim | number | tag | source doc (label, section) | status |
|---|---|---|---|---|
| depth flips prefill; Vulkan owns decode (Qwen3.6-35B-A3B, July) | depth 0: 3880 vs 3381; 32768: 2166 vs 1412; decode 115.0 vs 75.2 | `MEASURED` | 2026-07-11 sweep-35b-rocm-vs-vulkan, §Cross-backend | fix first: ROCm build label (b9949-rocm called b1295 and b9950); 2 depths, below iron rule 16's ≥4, no exponent |
| ROCm build drift b10375 → b10909 at 30720 | 489.6 → 686.2 (+40.2%); Vulkan +4.0% | `MEASURED` | 2026-09-11 15:37 llamacpp-b10909-build-check, §Results per depth | quotable; r=3, llama-bench, no MTP; the Vulkan baseline is b10655, not b10375 |
| stew675 at 32768 | ROCm 827.6 → 994.1 (+20.1%); Vulkan 828.9 → 730.2 (−11.9%) | `MEASURED` | 2026-09-15 stew675-buildcmp, §Results | fix first: REPS=1; stock arms are different commits (b10969 vs b10909) |
| Gemma-4-31B on RADV vs ROCm | device loss ~65.5k / ~24.5k; ROCm decode 11.6 tok/s, 56.6% TS n=1 | `MEASURED` | 2026-07-19 ornith-vs-gemma, §Gemma-4-31B-it-qat | quotable; Mesa of that date; the doc's Ornith-vs-35B ratios now read ~1.7× decode (70.9 vs 120.1 t/s) and ~1.8× full reply (`INFERRED`, CORRECTED 2026-11-23); its 35B row is reused from the 2026-07-14 campaign (CORRECTED 2026-11-23) |
| ROCm builds load the old runtime | core-10.0 resolved, 10.1 active | `MEASURED` | 2026-10-07 rocm-10.1-vs-10.0-7.13, §What this means… | quotable |
| b11448-rocm vs stew675 | 312 → 276 t/s, −11.5% | `MEASURED` | 2026-10-08 llamacpp-b11448-build-check (1555) | do not quote: single manual pass, contention caveat, the 10-08 checks disagree on which arm failed |
| same-commit Vulkan vs ROCm curve, dense + MoE | — | — | new campaign | to measure (AN §4.3 row S2.4) |

**Visuals** — Existing (by name): `campaigns/perf/2026-09-15-2016-muse-glimmer-vulkan-vs-rocm/results/charts/depth_prefill.svg` and `depth_decode.svg` (Vulkan vs ROCm, 8k–98k), build-confounded by its own doc; usable only as "what a confounded comparison looks like". To make: the hero, prefill and decode vs depth per backend for the dense and the MoE model, from the new campaign via `bench/core/report.py`; the decision table as a table, not a chart. PNG export.

**Do not claim**
- Any backend verdict from the 2026-07-10 tuning-optimum row (3221 vs 1927, 114.3 vs 78.4): unmatched blobs and ROCm build, ~7k prompt in a "64K" window (TOPIC-MAP T02).
- "The patch" as the cause of the stew675 deltas: base commits differ per arm, REPS=1.
- The muse-glimmer depth pair as a backend comparison (three arms, three builds).
- The CASK 1.57x → −47% driver story: `CLAIMED` from an off-repo log.
- That Gemma still device-losts on RADV: not re-tested after Mesa 26.2.4.
- Anything about b11448 ROCm `-fa on`: it currently faults (below).

**Before writing**
- [ ] Clear the precondition: llama.cpp ROCm `-fa on` aborts with a permission fault on ROCm 10.0 and 10.1, clean with `-fa off` (`MEASURED`, 2026-10-07 rocm-fa-hsa-memory-fault; TOPIC-MAP T12). Run the T12 kernarg test first: `investigation` campaign, b11448-rocm `-fa on`, default vs `HIP_FORCE_DEV_KERNARG=0`, 10 boots each (AN §4.3 row S2.4).
- [ ] Isolate ROCm arms: the second ROCm arm of a sequential compare faults on its first kernel even on a clean GPU (`MEASURED`, 2026-10-08 llamacpp-b11448-build-check 15:55); `gpu_exclusive.sh` before each arm.
- [ ] Reconcile two reports before stating that `-fa on` currently faults: 2026-10-07 rocm-fa-hsa-memory-fault says a clean `b11448-rocm` with `-fa on` crashes on a free GPU, 2026-10-08 15:55 llamacpp-b11448-build-check says a standalone `b11448-rocm` run with `-fa on` completed (found in the skeleton review 2026-11-23).
- [ ] Run the same-commit curve via `gen_campaign.py` throughput kind, builds by `/llamacpp-build` (several nights, `INFERRED`; AN §4.1 table).
- [ ] Fix the build-label errata (b9949-rocm / b1295 / b9950) and resolve the 2026-10-08 build-check contradiction (AN §6.2, build-checks row; CANDIDATES §4 findings/llamacpp).
- [ ] Commit the CASK log before using the T13 sidebar (AN §3.8).
- **Kill outcome:** the kernarg test does not clear the `-fa on` fault, so the ROCm arms must run `-fa off` and backend is confounded with FA. Then S2.4 shrinks to a tier-B history piece ("three answers in four months") with no current verdict. If the same-commit curves put one backend ahead at every depth on both models, the thesis "no stable answer" falls; publish the decision table under a new title instead.

**Teaser angle:** three backend verdicts in four months on one card; the variable was the build, not the backend.
**Forward link:** S6.3 (the stack we would run today), which takes S2.4's decision table as its backend line.
