# Series S5 — vLLM and Radiance on AMD: article skeletons

**Updated 2026-11-23** after the errata pass on the source reports (CANDIDATES §4 tags; markers dated 2026-11-23 in the reports).

**Date:** 2026-11-23. **Plan:** `2026-11-23-0830-article-series-analysis.md` §3.5 (tiers, errata and measurements are defined there). Every number below is copied from `docs/articles/CANDIDATES.md`, `docs/articles/TOPIC-MAP.md`, the plan's digests or the named source section, which was opened for each figure in a key-numbers table; nothing was recomputed.

## Series card

- **Reader:** operators of vLLM forks (Sly) and native Radiance on AMD consumer cards; HIP and speculative-decoding developers.
- **Arc:** On this card the vLLM fork track only became worth running when a separate drafter lifted 27B decode several-fold (S5.1). Then three shipped defaults or environment details turned out to be traps: kernel arguments in device memory produced a random fault that `/health` never saw (S5.2), Cactus δ 0.5 made agents loop (S5.3), and the EMULATION MoE backend held a 35B-A3B at ~16 tok/s (S5.4). The reader learns which defaults to distrust and which metric (wall per task, not tok/s) to use.
- **Reading order** (development): S5.1 → S5.2 → S5.3 → S5.4. **Publishing order** (AN §5): S5.4 (#4) → S5.2 (#6) → S5.3 (after the first ten, first in that list) → S5.1 (after the first ten). The narrative "the fork is worth it" (S5.1) arrives last because it is tier C.
- **Link chain:** S5.4 → S5.2 (and S6.2) · S5.2 → S5.3 · S5.3 → S5.1 (δ 0 is the setting S5.1's drafter numbers use) · S5.1 → S4.3 (the same-day three-engine comparison). Each post links back to S1.1 for the method.
- **Every post repeats** (beyond AN §6.1): image tag with digest (`vllm-sly-radiance:1.6.0/1.8.1/1.9.1-rocm10.1`, `radiance:1.16.0`) and its vLLM version; checkpoint as `org/name@sha` (amd Quark AWQ MXFP4 ≠ RedHatAI MXFP4 ≠ keptn w4a8); drafter and k; MoE and attention backend; Cactus δ and fade/cap; fp8 KV; `--max-model-len`; gpu-mem-util; **power cap 210 W** (all S5 runs were capped); kernel 7.0.0-34 or -38; `HIP_FORCE_DEV_KERNARG` state; chat template; and **which statistic** (p50 = slower of 2 reps in 0900/2232, mean of 3 in 1746).

---

## S5.1 — A drafter against the model's own MTP head: DFlash2 on a 27B
**Tier:** C (small) · **Sources:** new; T09, C7 §5a, C8 §1, C5 §5, C2 §3d/§4b · **Publishing slot:** after the first ten · **Size:** long form ~110 lines, teaser ~1,500 chars
**Hook:** A 1.2 GB drafter took a 27B on vLLM from 33.8 to 136.6 tok/s decode at 8k on one AMD card. At stock acceptance it also beat the model's own MTP head at three of four depths, and the price was paid in KV pool and cache granularity, not in prefill.
**Thesis:** A separate DFlash2 drafter multiplies 27B decode at every measured depth and beats the built-in MTP head at δ 0, at a known cost in cached-prefix alignment and KV pool; KL shows no resolved DFlash cost.
**Outline**
1. *Why the fork track needed a drafter* — no-spec Sly decode was below llama.cpp+MTP; one variable added: 33.8 → 136.6 at 8k, 17.9 → 100.5 at 136k (`MEASURED`, 2026-10-22 vllm-sly-mxfp4-dflash, What moved the needle).
2. *Decode becomes acceptance-bound* — verify-step rate k −0.06 vs AR −0.23 (`INFERRED`, same doc); decode follows τ, so quote τ and the task beside every rate.
3. *Drafter vs own MTP head at δ 0* — DFlash2 k=7 vs MTP k=4 at 10k/50k/100k/145k, tie at 50k (`MEASURED`, mean of 2, 2026-10-30 vllm-redhat-sly191-d0-dflash-depth §Summary); fewer accepted tokens but cheaper steps, 36.8 → 44.4 ms vs 51–54 ms (`INFERRED`).
4. *What δ 0.5 adds* — acceptance only: DFlash2 +29/+30/−7 %, MTP −5..+8 % (`INFERRED`, same doc); forward reference to S5.3 for why not to take it.
5. *The bill* — KV pool −20 %, prefix alignment 64 → 880 tokens, prefill unchanged (`MEASURED`, 1406 Consequences 6 and What moved the needle).
6. *Quality side* — KL d vs d0: forced difference not resolved, greedy 0.0059 (`MEASURED`, 2026-11-09 27b-arms-kld §5); closeness, not task quality.
7. *The 10k figure* — 0900 Summary and 1746 §Results now carry an OPEN CONFLICT note (2026-11-23): at matched δ 0 / ctx 262000 the per-request values overlap, so 100.2 vs 86.9 is within request-to-request spread at this n, and the gap to 122.3 is the δ 0.5 acceptance gain (accept length ×1.29 at 10k); a rerun is advised. To be measured: the 27B Sly 1.9.1 rerun at ctx 110000 and 262000, δ 0 and 0.5, ≥4 depths, with exponent and R².
8. *What we have not proven* + provenance footer.

**Key numbers**

| claim | number | tag | source doc | status |
|---|---|---|---|---|
| drafter vs no spec, one variable | 33.8 → 136.6 tok/s at 8k; 17.9 → 100.5 at 136k | MEASURED | 2026-10-22 vllm-sly-mxfp4-dflash, What moved the needle | quotable (Sly 1.6.0, amd Quark AWQ MXFP4, ctx 150000) |
| DFlash2 vs MTP at δ 0, 10k/50k/100k/145k | 100.2 / 73.9 / 93.9 / 80.5 vs 62.8 / 73.7 / 73.0 / 68.0 tok/s | MEASURED, mean of 2 | 2026-10-30 vllm-redhat-sly191-d0-dflash-depth §Summary | quotable with n=2 and 256-token outputs; 50k is a tie |
| DFlash2 step cost by depth | 36.8 → 44.4 ms, exponent −0.068, R² 0.895 (the doc's fit table; rounded to 0.90 in its §Summary and in 0900's Limits) | INFERRED, 4 points | same doc, fit table and §Summary | quotable as R² 0.895 |
| cost of the drafter | KV pool 433,957 → 345,297 tok (−20 %); prefix alignment 64 → 880 tok | MEASURED | 1406 Consequences 6 | quotable |
| DFlash quality cost | greedy KL(d0‖d) 0.0059 [0.0028, 0.0144], 16 prompts; forced +0.0031 not resolved | MEASURED | 2026-11-09 27b-arms-kld §5 | quotable as closeness only |
| 27B Sly DFlash2 decode at 10k | 122.3 (Sly 1.8.1, δ 0.5, ctx 110000, 0900) vs 100.2 (1.9.1, δ 0, ctx 262000, 2232) vs 86.9 (1.9.1, ctx 262000, 1746) | MEASURED each | 0900 §Summary OPEN CONFLICT note; 1746 §Results OPEN CONFLICT note (2026-11-23) | quotable with the open conflict stated: per-request values at matched δ 0 / ctx 262000 overlap (91.02 / 109.32 vs 97.51 / 82.54 / 80.61), 100.2 vs 86.9 within request-to-request spread at this n; 122.3 vs δ 0 gap = δ 0.5 acceptance gain (accept length ×1.29 at 10k); rerun advised |
| DFlash2 / no-spec ratio | 6.78 / 4.65 / 4.63 at 10k/50k/100k | INFERRED from p50 | 0900 §Summary | quotable only with "δ 0.5, Sly 1.8.1, ratios of p50" |

**Visuals** — existing (fit judged by name except where the doc was opened): `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/charts/{depth_decode,depth_prefill,conv_decode,conv_ttft,conv_prefill_new,memory,power_phase}.svg`; `campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth/results/charts/{depth_decode,depth_prefill,memory,power_phase}.svg` (opened: plots the p50 = slower rep; δ 0.5 runs are not drawn). To make: one DFlash2 vs MTP vs no-spec decode-by-depth chart from the rerun, by `bench/core/report.py`; it cannot split δ 0 and δ 0.5 today because it keys series by engine name (tool gap stated in 2232 Methodology: extend `report.py`, do not hand-draw).
**Do not claim** — that DFlash is lossless (greedy runs diverge on all 16 prompts); that the 1406 and 2232 numbers compare (different checkpoint, Sly 1.6.0 vs 1.9.1, ctx 150000 vs 262000); a single "27B decode on Sly" number; any rate beyond 145k; decode as a power law of depth (it follows acceptance); anything about real agentic output (probes are 256 tokens of review thinking); any result without the 210 W cap stated; that DFlash vs the image's n-gram lookup draft are separated (1406 OPEN).
**Before writing** — [ ] run the AN §4.3 S5.1 row, or confirm the arms-speed arms cover it (AN §4.2 says S4.3 "strengthens S5.1"); [x] reconcile 122.3 / 100.2 / 86.9 in 0900 (AN §6.2, first row) (done in the errata pass 2026-11-23: 0900 §Summary and 1746 §Results carry an OPEN CONFLICT note — 100.2 vs 86.9 within request-to-request spread at matched δ 0 / ctx 262000, gap to 122.3 attributed to δ 0.5; a rerun holding δ, ctx, template, temperature, sampling, rep count and statistic fixed would settle it); [ ] state that open conflict whenever a 10k figure is quoted, one figure with its δ, ctx and statistic; [x] 2232's R²: 0.895 is the report's own fit-table value, 0.90 its rounding in the §Summary and in 0900's Limits; quote 0.895 (settled in the skeleton review 2026-11-23). **Kill outcome:** the rerun shows DFlash2 at δ 0 within rep spread of MTP at ≥3 of 4 depths, or the reconciled 10k figure falls to MTP's level; then the piece shrinks to a section of S4.3.
**Teaser angle:** the drafter that made the fork track worth running, and what it costs you in cache. **Forward link:** S4.3, three engines on one model on one day.

---

## S5.2 — A random GPU memory fault, a cleared bit 44, and one environment variable
**Tier:** A · **Sources:** C10, T12 · **Publishing slot:** #6 · **Size:** long form ~120 lines, teaser ~1,500 chars
**Hook:** A vLLM engine on our AMD card hung on about half its boots while `/health` kept answering OK. The fault address turned out to be a valid pointer with one bit cleared, and one environment variable made it go away.
**Thesis:** A fault on about half the boots; each suspect fell to a test; a pointer log showed bit 44 cleared; moving kernel arguments to host memory stopped it; `/health` said OK throughout; the fix was demoted, then set again.
**Outline** (C10's six sections kept; departs only in §4, which leads with the limits, and §6, which states the drop date once)
1. *Symptom* — first-request `HSA_STATUS_ERROR_MEMORY_FAULT`, then a hang and a dead engine while `/health` answers: 387 s hang (`MEASURED`, 2026-10-22 vllm-sly-mxfp4-dflash-170k FAILED rows); EngineDeadError ~6.5 min after the hang (`MEASURED`, 2026-10-22 vllm-sly-mxfp4-depth).
2. *Suspects that fell* — A-tiled path (folded kernel faulted too), RAM tier, Sly 1.5.1, ctx 120k–180k, 256-row padding, split prefill, the kernel 7.0.0-38 driver (-34 faulted too) (`MEASURED`, 0023 Logical path rows 1–9; 1643 Update 17:20).
3. *The pointer log* — down_proj weight `0x7c930da00000` read at `0x6c94bc6a2000` (`MEASURED`, one log, ptrlog-4); cause = corrupted kernel-argument pointer (`INFERRED`, strong).
4. *The fix and its limits* — `HIP_FORCE_DEV_KERNARG=0`: 3/3 boots × 4 Claude turns clean, +1 via llama-swap; verified on kernel -34 only; luck ≈ 8 % (`INFERRED`).
5. *A sibling, not the same bug* — llama.cpp ROCm `-fa on` permission fault (2026-10-07 rocm-fa-hsa-memory-fault); same `0x6…` address shape, link untested (0023 says "probably", `INFERRED`).
6. *Fix → rule → history* — default in every profile, dropped from the `sly-official` recipe once (user decision 2026-10-24, first committed without it 2026-10-25, `fc10188`; historical.md and settings.md, CORRECTED 2026-11-23), set again defensively since 2026-11-17 because kernel -38 faulted without it (settings.md). Lesson: watch the log for `MEMORY_FAULT`, not `/health` (iron rule 15; hipfire's 7/19 wedged boots, 2026-09-10 hipfire-final-analysis §4.1).
7. *What we have not proven* + provenance footer.

**Key numbers**

| claim | number | tag | source doc | status |
|---|---|---|---|---|
| fault rate without the fix | ~12 of ~21 boots | MEASURED | 2026-10-23 vllm-gpu-fault-solved-hip-kernarg §Summary | quotable ("this session", approximate counts) |
| fix result | 3/3 boots × 4 Claude turns, 0 faults (+1 clean via llama-swap) | MEASURED | same, §Summary; C10 §4 | quotable as small n |
| chance of 3 clean boots by luck | ≈ 8 % (0.43³, 3 boots), then ≈ 3 % (0.43⁴, 4 boots incl. one through llama-swap) | INFERRED | same, §Summary (8 %) and §Consequences 2 (3 %) | quotable with tag and the boot count |
| the bit-44 evidence | `0x7c930da00000` read at `0x6c94bc6a2000` | MEASURED once | same, §Summary | quotable; cause stays INFERRED |
| hang while `/health` OK | 387 s; ~6.5 min; 5–16 min | MEASURED | 1506 FAILED rows; 1324 FAILED rows; 1643 finding 2 (superseded) | quotable, one source per figure |
| speed with the fix | decode median 111–150, prefill median 2.4–3.0k tok/s | MEASURED, 10 s log windows | 0023 §Summary | quotable (not a probe, not depth-matched) |
| recipe drop date | decided 2026-10-24 (user decision); first committed without the variable 2026-10-25 (`fc10188`) | — (git dates) | `docs/guides/vllm/historical.md` L22 and `settings.md` L113, both CORRECTED 2026-11-23 | quotable (both dates are right; name which is which) |

**Visuals** — no committed chart charts faults, boots or pointer state (digest 02, C10: none). To make: a hand-drawn timeline 2026-10-22 → 10-23 → drop → 2026-11-17 (AN §6.4; no tool owns diagrams, iron rule 6c: state it) and, optionally, a suspects table as the second visual. Both need PNG export.
**Do not claim** — that the root cause is proven (one pointer log); that the fix holds on kernel -38 (verified on -34 only; -38 gate open); that the llama.cpp ROCm `-fa on` fault is the same bug; any fault rate as a probability (counts are approximate, one session); that the 0023 speed figures are a benchmark; that the A-tiled path caused it (refuted); Sly 1.8.1/1.9.1 behaviour without the variable (the GEMM fault was not seen there per settings.md, a different claim).
**Before writing** — [x] the three cross-note wordings: 1745 kernel -38 as first suspect, 1506 "not safe for unattended long agent runs", 0023's `docs/plans/…/claudetest.sh` path (AN §4.1 row S5.2; CAND §4 rocm-driver, vllm) (done in the errata pass 2026-11-23: 1745 has a SUPERSEDED note — -34 also faulted, link to the llama.cpp fault stays `INFERRED`, untested; 1506 has SUPERSEDED notes pointing to 0023; 0023's path now reads `campaigns/investigation/2026-10-22-1925-vllm-mxfp4-gpu-fault/claudetest.sh`, and its meta and a SUPERSEDED note give the drop and re-set history); [x] state the drop date once (done in the errata pass 2026-11-23: decided 2026-10-24, first committed 2026-10-25, both docs now say so); [ ] say "verified on kernel -34 only, set again defensively since 2026-11-17" (AN §3.5); [ ] name the checkpoint as Qwen3.8-27B (amd Quark AWQ MXFP4) on Sly 1.5.1/1.6.0.
**Teaser angle:** a health check that never touches the GPU will say OK during a hang. **Forward link:** S5.3, a default that did not crash but looped.

---

## S5.3 — Faster per token, slower per task: lossy acceptance traps an agent in loops
**Tier:** A (the 0900 and 1725 errata are handled; it stays a case study with quality open, n=1 per arm) · **Sources:** C8, T11 (T18) · **Publishing slot:** after the first ten (first in that list) · **Size:** long form ~115 lines, teaser ~1,500 chars
**Hook:** At Sly's default δ 0.5 our 27B decoded 65 % faster per token and took 2.4x as long to finish the same review step. It wrote 4.1x the tokens, half of them inside seven thinking loops.
**Thesis:** Relaxed speculative acceptance (Cactus δ) raises tok/s and raises wall time and tokens per task; measure per task.
**Outline** (C8's six sections; departs by presenting one case study with quality open, by dropping the 0900 decode figure, and by moving "why it helps a drafter" into one line with a link to S5.1)
1. *Why δ looks free* — δ 0.5 raises DFlash2 accept length +29/+30/−7 % and MTP −5..+8 % (`INFERRED`, 2026-10-30 vllm-redhat-sly191-d0-dflash-depth); on a tok/s chart it is a win.
2. *The 1.8.1 incident* — 9 runaway blocks, 0/3 briefs in the 3 h cap, 72.8 % of decode windows in loops; compaction then failed 15 times (`MEASURED`, 2026-10-30 dpf-brief-fix-heretic-vs-redhat §Summary, Loop: cause, test, fix).
3. *The 1.9.1 measurement* — δ 0 vs 0.3 vs 0.5 on one step: decode, wall, tokens, loop blocks, blind grade (`MEASURED`, n=1 per arm, 2026-10-31 redhat191-sharp-w208-blind).
4. *The mechanism* — on a confident draft the 1.8.1 rule accepts with probability 1 once p ≥ 0.5, so a repetition is absorbing; 0/3 top loops escaped (`MEASURED`); the table of accept/escape is `INFERRED` arithmetic from the code (2026-10-31 reasoning-replay-sharp-template-cactus-loops §5).
5. *The 1.9.1 fade/cap* — 2/3 top loops escaped, 4 of 6 onsets before the 4,096-token fade (`MEASURED`, same §5); upstream 20/32 → 3/32 loops (`CLAIMED`, known-issues, Sly issue 164).
6. *What to measure instead* — wall per step and output tokens per task; δ 0 as the default; the decode it costs (1552 §Summary: 70.4 / 80.1 vs 113.2 tok/s on non-loop windows, about −29 to −38 %, `INFERRED`; on 1.9.1, 55.8 vs 92.0 from the table below).
7. *What we have not proven* — n=1 per arm; quality open; not a controlled A/B on 1.8.1.

**Key numbers**

| claim | number | tag | source doc | status |
|---|---|---|---|---|
| per-token speed, δ 0.5 vs δ 0 | 92.0 vs 55.8 tok/s decode (+65 %) | MEASURED, n=1 per arm | 2026-10-31 redhat191-sharp-w208-blind §Results | quotable as case study |
| per-task cost | wall 5,337 vs 2,182 s (2.4x); generated 491,925 vs 120,001 tok (4.1x) | MEASURED, n=1 | same, §Results, Consequences 1 | quotable as case study |
| loops | 7 loop blocks = 239,521 tok, one at the 64,000 output cap | MEASURED | same, §Results | quotable |
| quality | blind 16/38 vs 21 (δ 0) and 22 (anchor), one grader | MEASURED | same, §Blind grading | quotable only as "on the pre-registered threshold, open" |
| 1.8.1 incident | 9 runaway blocks; 0/3 briefs in 3 h; 777 of 1,067 windows (72.8 %) in loops | MEASURED | 2026-10-30 dpf-brief-fix-heretic-vs-redhat §Summary | quotable; not a controlled A/B (runbook and briefs differ) |
| escape from top loops | 1.8.1 0/3; 1.9.1 2/3 | MEASURED | 2026-10-31 reasoning-replay-…-cactus-loops §5 | quotable; mechanism partly INFERRED |
| decode cost of δ 0 (Sly 1.8.1, RedHat, W2-08) | δ 0 70.4 / 80.1 tok/s (non-loop windows, part 1 / 2) vs δ 0.5 113.2 (non-loop windows); about −29 to −38 % | MEASURED rates; the percentage INFERRED (different content and depth) | 1552 §Summary, table row "Decode tok/s, non-loop windows" and the "Its cost" bullet | quotable with "different content and depth"; never 75.3 vs 101.8 (that pair is RedHat δ 0 vs heretic, another model) and never a bare "~38 %" |

**Visuals** — existing (by name): `campaigns/agentic/2026-10-31-0000-redhat191-sharp-w208-blind/results/charts/{agentic_speed,agentic_loops}.svg` (the 1.9.1 run; embedded by its doc). None for the 1.8.1 incident or the δ acceptance change. To make: the accept/escape table as a small line chart of h vs p per rule (hand-made from the 1745 formula table; no tool owns it, iron rule 6c: state it) — or keep it as a table, which is the safer choice.
**Do not claim** — that δ 0.5 lowers review quality (n=1, the 5-point drop sits exactly on the threshold); that the loops come only from δ (heretic at δ 0.5 recovered from one; the 1.9.1 run changes four things vs 1.8.1); that 1.9.1 fixes it; the 1725 keep-newest k=1 recommendation as loop-safe (1725 now says k=1 does not prevent δ 0.5 loops; our one k=1 run at δ 0, 2026-10-31 redhat191-sharpsly2-w208-blind, hit the 3600 s cap without completing step A); any 10k DFlash2 decode figure from 0900 (0900 and 1746 carry an OPEN CONFLICT note: the δ 0 figures are within request-to-request spread, 122.3 is a δ 0.5 figure); that onset tokens are exact (estimates); that δ 0.3 is safe (it skipped the blind step, FAILED, and its "loop signal" was repeated import lines).
**Before writing** — [x] avoid or fix the 0900 decode conflict (AN §4.2 S5.3, §6.2 first row) (done in the errata pass 2026-11-23: 0900 §Summary carries an OPEN CONFLICT note; this piece still quotes no 0900 decode figure); [x] do not cite 1725's k=1 meta as loop-safe, or fix its meta (AN §6.2) (done in the errata pass 2026-11-23: 1725's meta now recommends k=1 "at δ 0 (never run on our workload)" and says k=1 does not prevent Cactus δ 0.5 loops); [ ] frame as a case study with quality open (AN §3.5, owner decision 7 in AN §7); [ ] name the checkpoint RedHat Qwen3.8-27B-MXFP4. Upgrade to a result (tier C, AN §4.2): a second δ 0.5 rep on Sly 1.9.1, same brief, via `gen_campaign.py` `kind: agentic`. **Weakening outcome:** a second δ 0.5 rep that finishes without loops and within ~1.2x δ 0's wall turns the piece into "sometimes loops" and drops the 2.4x hook.
**Teaser angle:** tok/s is the wrong scoreboard for an agent. **Forward link:** S5.1, the drafter whose numbers hold at δ 0.

---

## S5.4 — One flag, 6.6x: where vLLM's MoE decode gap came from
**Tier:** A · **Sources:** C3, T09 (T23 for headroom) · **Publishing slot:** #4 · **Size:** long form ~115 lines, teaser ~1,500 chars
**Hook:** One vLLM flag took a 35B-A3B MXFP4 model from 16.6 to 110.2 tok/s decode at 10k on one AMD R9700. The GPU was never the problem; the default MoE backend was.
**Thesis:** The default EMULATION MoE backend, not the GPU, held a 35B-A3B MXFP4 model back; one flag fixed most of it; our own "no 35B reaches 200 tok/s" verdict then fell to a measurement.
**Outline** (departs from C3: every Sly number comes from the findings doc 1746, the 1630 research doc appears only as "the prediction, then the test", ROCM_ATTN is dropped, and no 27B reference number is used)
1. *The gap* — Qwen3.5-35B-A3B MXFP4 on Sly 1.9.1 at 16.6/15.4/15.8 tok/s with DFlash K=7 (`MEASURED`, mean of 3, 2026-11-04 ornith15-radiance-vs-sly-35b-27b §Results).
2. *The diagnosis, as a prediction* — ~96 GB of traffic per step under EMULATION (`INFERRED`, 1630 §2); 640 GB/s (`CLAIMED`); 1630 predicted 40–80 tok/s.
3. *The test* — `--moe-backend triton_unfused`: 110.2/92.9/67.3; step ~173 → ~27 ms at 10k (`INFERRED`, 1746 Consequences 1).
4. *What the flag costs* — prefill −14–21 %, KV 305,666 → 448,702 tokens (`MEASURED`, settings.md `--moe-backend triton_unfused`); BF16 activations instead of the checkpoint's quantized ones; MTP cannot load with it on an unquantized MTP layer.
5. *The verdict we got wrong* — "nothing reaches ~200 tok/s" (1702 before correction) vs Ornith 1.5 w4a8 on native Radiance 1.16.0 at 219.8/205.0/174.5 (`MEASURED`); model and engine change together.
6. *Other defaults that cost* — fp8 KV as an exact null on a hybrid (65,381 / 138,416 tokens, `MEASURED`, 2026-09-12 vllm-window-budgets-and-rocm-knobs A3); Radiance's 96 MiB default headroom: 113 MiB free at peak, desktop crash ~7 min later (`MEASURED`; cause `INFERRED`, 1746 Consequences 6).
7. *What we have not proven* — correctness of `triton_unfused` (or the check's result, see Before writing), 3 depths, short replies.

**Key numbers**

| claim | number | tag | source doc | status |
|---|---|---|---|---|
| flag A/B, decode at 10k/50k/100k | EMULATION 16.6 / 15.4 / 15.8 vs `triton_unfused` 110.2 / 92.9 / 67.3 tok/s | MEASURED, mean of 3 | 2026-11-04 ornith15-radiance-vs-sly-35b-27b §Results | quotable (Sly 1.9.1, DFlash K=7, ctx 262000, 210 W, 256 tok) |
| the 6.6x | 16.6 → 110.2 at 10k | INFERRED ratio of MEASURED rows (1702 meta now says so: "the 6.6x is INFERRED, 110.2 / 16.6 from rows dflash-unfused-10000 and dflash-k7-10000") | 1746 §Results | quotable as INFERRED |
| step time | ~173 → ~27 ms at 10k | INFERRED | 1746 Consequences 1; 1702 Root cause | quotable |
| cost of the flag | prefill −14–21 %; KV 305,666 → 448,702 tok | MEASURED, short replies | `docs/guides/vllm/settings.md` §`--moe-backend triton_unfused` | quotable |
| the fallen verdict | Ornith 1.5 w4a8, native Radiance 1.16.0, MTP K=3: 219.8 / 205.0 / 174.5 tok/s | MEASURED, mean of 3 | 1746 §Results | quotable; model and engine change together |
| 100k EMULATION decode | 15.8 (mean of 3, 1702/1746) vs 14.22 (p50, 1630) — same rows, requests 19.22 / 14.22 / 14.08, label `dflash-k7-100000` | MEASURED | 1746 §Results; 1702 NOTE 2026-11-23 ("same data, different statistic, not a conflict") | quotable: use 1746's 15.8 (mean of 3); never both |
| 27B reference on Sly | 86.9 / 96.0 / 82.5 at 10k / 50k / 100k (1746); at 10k: 86.9 (1746) vs 100.2 (2232) vs 122.3 (0900) | MEASURED | TM T09; 0900 §Summary and 1746 §Results OPEN CONFLICT notes (2026-11-23) | do not quote: the outline uses no 27B reference; if ever needed, quote one figure with δ, ctx and statistic and the open conflict |

**Visuals** — existing (by name, outside `results/charts`): `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1740-27b-sly-baseline/comparison/charts/{depth_decode,depth_prefill}.svg` (backs §5 at most). To make: one bar pair for the flag A/B from the 1746 campaign rows (AN §6.4), by `bench/core/report.py` if it can draw a two-arm bar at three depths (not checked; if not, extend it rather than hand-draw); PNG export.
**Do not claim** — that `triton_unfused` output is correct (only a sanity prompt that never finished thinking); that it is recommended by AMD or vLLM (it is not; a community model card is `CLAIMED`); MTP on it; anything past 100k or a fitted exponent (3 depths, iron rule 16); that Radiance beats Sly on the same model (Ornith arms change model, engine, format and activations at once); that the no-drafter or MTP arms measure backend cost (0 CUDA graphs captured); the ROCM_ATTN 2.8 tok/s row (quarantined, rule 18); "35B vs 27B 2x" as a headline (needs a 27B reference); coding quality of any arm (untested).
**Before writing** — [ ] owner decision 2 (AN §7): run the short correctness check first (greedy token agreement or a few TS tasks, `triton_unfused` vs EMULATION; tier C, small) or publish speed-only with "correctness untested" in the first screen; [x] one source per number: 1746 for every Sly figure, 1630 step time as `INFERRED` (AN §3.5, CAND §4 research) (done in the errata pass 2026-11-23: 1630's meta tags the ~180 ms step `INFERRED` from MEASURED decode rate and spec counters; its "no non-emulated MXFP4 MoE" row now names `triton_unfused` as the one untested candidate, SUPERSEDED by 1746; 1702 notes 15.8 vs 14.22 as mean vs p50 of the same rows) — still quote every Sly figure from 1746; [ ] drop the ROCM_ATTN row; [ ] no single 27B reference number (AN §6.2); [x] 1535 §2 MTP-off row superseded if §6 quotes pool sizes (CAND §4 vllm) (done in the errata pass 2026-11-23: 1535 §2 has a SUPERSEDED note pointing to the §2c `c3 rerun` row — 184 320-token pool, 5.00×).
**Teaser angle:** the default that cost 6.6x, and the verdict of ours it overturned. **Forward link:** S5.2, the fault that hid behind `/health`.
