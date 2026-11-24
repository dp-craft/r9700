# Number ledger — s5-4 "One vLLM flag" (draft 2026-11-24, revised 2026-11-24, pass 2; owner decisions 10–11 applied 2026-11-24; figure-review pass 2026-11-24; tool-fix pass 2026-11-24)

**Abbreviations.**
`1746` = `docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md` ·
`1702` = `docs/research/vllm/2026-11-04-1702-qwen35-35b-a3b-radiance-config-alternatives.md` ·
`1630` = `docs/research/vllm/2026-11-04-1630-qwen35-35b-a3b-vllm-rocm-decode-gap.md` ·
`0912` = `docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md` ·
`KI` = `docs/guides/vllm/known-issues.md` · `SET` = `docs/guides/vllm/settings.md` · `VER` = `docs/guides/vllm/versions.md` ·
`RUN` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/` ·
`K7` = `RUN/dflash-k7/results.jsonl` (arm `EMULATION`) · `UNF` = `RUN/dflash-unfused/results.jsonl` (arm `triton_unfused`) ·
`ORN` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl` ·
`SCR` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/scripts/2026-11-04-1557-35b-perf-10k-50k-100k/perf.sh` and `perf3.sh` ·
`PROF` = `stack/serve/vllm/profiles/sly-amd/qwen35-35b-a3b-mxfp4{,-dflash}.env` and `stack/serve/vllm/profiles/sly-official/_engine.env` (as committed 2026-11-24) ·
"rows recomputed" = `python3` over the `kind=request` rows on 2026-11-24 (means printed in the "how checked" column).
Skeleton status = the Key-numbers table of `docs/analysis/series-s5-vllm-radiance.md` §S5.4 ("—" = not in that table; the
value is read from a cited source section or committed row, which the writer brief allows).

Dates, times of day, paths, line numbers, versions inside identifiers (image tags, commit shas, model names such as
35B-A3B, 3.5, gfx1201) and the planning header comment are not ledgered.

## Headline, summary and key table

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 1 | 16.6 / 15.4 / 15.8 tok/s | `EMULATION` decode at 10k / 50k / 100k, mean of 3 requests | MEASURED | 1746 §Results row "Qwen3.5-35B MXFP4, Sly, `EMULATION`"; K7 labels `dflash-k7-{10000,50000,100000}` | quotable | rows recomputed: 16.643 / 15.370 / 15.840 |
| 2 | 110.2 / 92.9 / 67.3 tok/s | `triton_unfused` decode, mean of 3 | MEASURED | 1746 §Results row "`triton_unfused`"; UNF labels `dflash-unfused-*` | quotable | rows recomputed: 110.167 / 92.890 / 67.273 |
| 3 | 6.6× | decode ratio at 10k | INFERRED | 110.2 / 16.6 = 6.64 (rows `dflash-unfused-10000`, `dflash-k7-10000`); 1702 meta; 1746 §What moved the needle | quotable as INFERRED | recomputed; unrounded means 110.167 / 16.643 = 6.62, both round to 6.6 |
| 4 | 6.0× | decode ratio at 50k | INFERRED | 92.9 / 15.4 = 6.03; 1746 §What moved the needle | — | recomputed (unrounded 6.04) |
| 5 | 4.2× (was 4.3×, changed in the figure-review pass 2026-11-24) | decode ratio at 100k, ratio of the unrounded means | INFERRED | unrounded means 67.2733 / 15.8400 = 4.247 (rows `dflash-unfused-100000`, `dflash-k7-100000`); the printed means give 67.3 / 15.8 = 4.26, which the earlier passes and 1746 §What moved the needle ("4.3x") printed as 4.3× (double rounding) | — | `figures.py check` on the new 100k annotation computed 4.2× (raw 4.24705) and stopped with exit 5 against the old 4.3×; recomputed by hand 67.2733 / 15.84 = 4.2470; the earlier "unrounded 4.25" was the 2-decimal value of 4.247, not a 1-decimal rounding |
| 6 | 3 (requests per depth; "mean of 3"; "3 depths") | repetitions per cell; depths measured | MEASURED | 1746 §Methodology (`--reps 3`); K7/UNF 3 request rows per label | quotable (statistic) | rows counted: 3 per label, 6 labels |
| 7 | 256 (experts) | experts per MoE layer | CLAIMED (model config) / code read | 1630 §2 cost model ("256 experts, 40 layers"); PROF header "256 experts x top-8" | — | read |
| 8 | ~96 GB | memory traffic per forward step under `EMULATION` | INFERRED | 1630 §2 "Cost model" table, "Total per forward ~96 GB" | quotable (skeleton outline 2, INFERRED) | read; 64.4 + 17.1 + 14.5 = 96.0 |
| 9 | 13.7–21.5% | prefill slowdown range with the flag | INFERRED | per-depth: (4,946 − 5,739)/5,739 = −13.8%; (3,721 − 4,740)/4,740 = −21.5%; (3,175 − 3,679)/3,679 = −13.7% (1746 §Results prefill means) | cost row quotable; range rewritten per plan §4 (not settings.md "14–21%") | recomputed from printed means and from rows (−13.82 / −21.50 / −13.67) |
| 10 | ~200 tok/s | the owner's decode target, where optimisation was meant to stop; a goal, not a measured limit (owner decision 2026-11-24, notes.md item 11); and the earlier verdicts quoted about it ("not demonstrated", "no candidate found") | CLAIMED (owner target; the F5 reference line carries the same key); verdict text quoted | 1746 §Summary ("reached the target of about 200 t/s decode"); 1630 meta ("200 t/s is not demonstrated for any 35B on this card") and §9 ("Probably not"); 1702 §Summary table and correction box | quotable (skeleton outline 5) | read 2026-11-24; relabelled from "MEASURED context" and the paraphrase "nothing reaches ~200" removed |
| 11 | 10k / 50k / 100k | nominal context depths (fixtures `codereview-{10000,50000,100000}`) | MEASURED (fixture names) | 1746 §Methodology; SCR | quotable | read |
| 12 | 10,157–10,159 / 49,324–49,327 / 97,950–97,953 | real prompt tokens per depth, both arms | MEASURED | K7/UNF `prompt_tokens` | — | rows: k7 10158/10159/10159, unf 10159/10158/10157; k7 49324/49324/49327, unf 49325/49325/49326; k7 97952/97953/97953, unf 97953/97952/97950 |
| 13 | 5,739 → 4,946 | prefill at 10k, `EMULATION` → `triton_unfused`, mean of 3 | MEASURED | 1746 §Results; K7/UNF `prefill_tok_s` | — (plan §4 lists these values) | rows: 5739.2 / 4946.1 |
| 14 | 4,740 → 3,721 | prefill at 50k | MEASURED | 1746 §Results; rows | — (plan §4) | rows: 4740.4 / 3721.4 |
| 15 | 3,679 → 3,175 | prefill at 100k | MEASURED | 1746 §Results; rows | — (plan §4) | rows: 3678.5 / 3175.5 |
| 16 | −13.8% / −21.5% / −13.7% | per-depth prefill change | INFERRED | see #9 | — (plan §4) | recomputed |
| 17 | ~173 → ~27 ms | step time at 10k | INFERRED | 1746 "Tokens per step" table (173 / 26.8); 1702 §Root cause; 2.88 / 16.6 = 173.5 ms, 2.95 / 110.2 = 26.8 ms | quotable | recomputed |
| 18 | ~187 → ~32 ms | step time at 50k | INFERRED | 1746 "Tokens per step" table (187 / 31.8); 2.88 / 15.4 = 187.0, 2.95 / 92.9 = 31.8 | — | recomputed |
| 19 | ~182 → ~44 ms | step time at 100k | INFERRED | 1746 table (182 / 43.9); 2.88 / 15.8 = 182.3, 2.95 / 67.3 = 43.8 (unrounded 2.9527 / 67.27 = 43.9) | — | recomputed |
| 20 | 305,666 / 448,702 tokens | KV pool at boot, `EMULATION` / `triton_unfused` | MEASURED (server log) | 1746 "KV capacity (log)" table; SET §`--moe-backend triton_unfused` | quotable | read in both |
| 21 | 31,597 and 31,327 MiB | peak VRAM per run | MEASURED (vram_sampler) | 1746 §Results "Peak VRAM MiB" | — | read |
| 22 | 32,624 (MiB) | VRAM the card reports | MEASURED | 1746 header "32624 MiB" | — | read |
| 23 | 2.88 and 2.95 | tokens per step, `EMULATION` / `triton_unfused` | INFERRED from MEASURED counters | `RUN/dflash-k7/spec.txt` 1 + 1518/807 = 2.881; `RUN/dflash-unfused/spec.txt` 1 + 1734/888 = 2.953; 1746 table | — | recomputed |
| 24 | 262,000 | context window (`--max-model-len`) | MEASURED (config) | 1746 §Results "ctx 262000"; SCR `MAXLEN=262000` | quotable (condition) | read |
| 25 | 7 (draft tokens) | DFlash K | MEASURED (config) | 1746 §Results "DFlash K=7"; PROF `SPEC_K 7` | quotable (condition) | read |
| 26 | 210 W | board power cap | MEASURED (hwmon) | 1746 header "power cap 210 W (`MEASURED`, hwmon `power1_cap`)" | quotable (condition) | read |
| 27 | 1.0 | probe temperature | MEASURED (config) | 1746 §Methodology `--temperature 1.0`; SCR | — | read |
| 28 | 0.93 | `--gpu-memory-utilization` | MEASURED (config) | SCR `GPU_UTIL=0.93`; 1702 §Measurements "util 0.93" | — | read |
| 29 | 8 GT/s x16 | PCIe link (slot-limited) | MEASURED (Radiance boot log) | 1746 header | — | read |
| 30 | 24.04, 7.0.0-38, ROCm 10.1 | OS, kernel, ROCm | MEASURED (header) / repo fixpoint | 1746 header (kernel 7.0.0-38); CLAUDE.md fixpoints (Ubuntu 24.04, ROCm 10.1); VER row sly-amd (ROCm 10.1 in image) | — | read |
| 31 | 32 GB | card memory class | CLAIMED (product spec) | CLAUDE.md fixpoints | — | read |

## Why it matters

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 32 | about 15 seconds / about 2.3 seconds | time to generate a 256-token reply at 10k, `EMULATION` / `triton_unfused` (revised: was "under 3"; tag changed MEASURED → INFERRED in the figure-review pass, matching Figure F2's `gen_time`) | INFERRED (difference of MEASURED fields per row, then the mean) | rows at 10k, mean of (total − TTFT): 17.124 − 1.770 = 15.35 s; 4.370 − 2.054 = 2.32 s | — | rows recomputed 2026-11-24 (15.35 / 2.32) |
| 33 | 35B, about 3B active, 8 of 256 | total parameters, active per token, experts routed per token | CLAIMED (model naming / config) | model name `Qwen3.5-35B-A3B`; PROF header "256 experts x top-8"; CLAUDE.md ("~3B active" for the A3B family) | — | read |
| 34 | 32 (values per block) | MXFP4 block size | CLAIMED (format spec) | PROF header "E8M0 block scales group 32" | — | read |
| 35 | about 16 tok/s | `EMULATION` decode, rounded | MEASURED | #1; KI §EMULATION "about 16 tok/s" | quotable | read |

## Setup and method

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 36 | 1.9.1, vLLM 0.32.0 | Sly image version and the vLLM it reports | MEASURED (image) | 1746 header; VER row sly-amd | — | read |
| 37 | 6-layer (drafter) | DFlash drafter depth | CLAIMED (drafter config, read into the profile) | PROF `qwen35-35b-a3b-mxfp4-dflash.env` header "6 layers 5-SWA+1-full" | — | read |
| 38 | δ 0 | Cactus acceptance off | MEASURED (config) | SCR `CACTUS_DELTA=0`; 1746 §Methodology (Cactus 0 named for the Ornith Sly arm; the Qwen arms' script sets 0) | — | read |
| 39 | 256 (generated tokens) | tokens per request | MEASURED | K7/UNF `gen_tokens` = 256 in all 18 rows; 1746 §Methodology `--max-tokens 256` | quotable (condition) | rows checked |
| 40 | 0 cached tokens | prefix-cache hits | MEASURED | 1702 §Measurements ("0 cached tokens"); `RUN/dflash-unfused/spec.txt` `prompt_tokens_cached_total 0.0` | — | read |
| 41 | one (boot, warm-up); concurrency 1 | runs per backend, warm-up request, parallel streams | MEASURED (config) | SCR (`--warmup 1` at first depth, `--concurrency 1`); 1746 §Methodology | — | read |
| 42 | 1 + 1,518 ÷ 807 = 2.88 | tokens per step, `EMULATION` | INFERRED from MEASURED counters | `RUN/dflash-k7/spec.txt`: drafts 807, draft tokens 5649, accepted 1518; 1630 §2 table | — | recomputed 2.881 |
| 43 | 1 + 1,734 ÷ 888 = 2.95 | tokens per step, `triton_unfused` | INFERRED from MEASURED counters | `RUN/dflash-unfused/spec.txt`: drafts 888, draft tokens 6216, accepted 1734; 1702 §Measurements | — | recomputed 2.953 |
| 44 | once per second | VRAM sampling interval | MEASURED (config) | SCR `vram_sampler.py --interval 1` | — | read |
| 45 | (generated tokens − 1) ÷ (total − TTFT); prompt ÷ TTFT | metric definitions | code read | `bench/core/capture_engine.py` `_request_metrics()` (vLLM has no server timings → wall-clock fallback) | — | code read; rows reproduce: mean of (gen−1)/(total−ttft) = 16.64 / 15.37 / 15.84 / 110.18 / 92.89 / 67.27 |
| 46 | 7 (copied from the 27B setup) | draft length provenance | MEASURED (config comment) | PROF `-dflash.env` "SPEC_K default 7 = the 27b's value" | — | read; no 27B rate quoted |
| 47 | 0it | CUDA graphs captured in the discarded arms | MEASURED (log line) | 1702 §Root cause; 1746 Consequences 2; KI §EMULATION "trap" | do not claim backend cost from them (honoured) | read |

## Results

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 48 | 15.4 and 16.6 (range) | `EMULATION` decode range over depths | MEASURED | #1 | quotable | read |
| 49 | 110.97, 91.39, 76.31 | `triton_unfused` requests at 50k | MEASURED | UNF `dflash-unfused-50000` reps 0–2; 1702 §Caveats ("111 / 91 / 76") | — | rows |
| 50 | 19.22, 14.22, 14.08 | `EMULATION` requests at 100k | MEASURED | K7 `dflash-k7-100000` reps 0–2; 1702 NOTE 2026-11-23 | quotable as per-request values; 14.22 appears only as one request, never as the cell statistic beside 15.8 | rows |
| 51 | 1.77 → 2.05 s; 10.41 → 13.25 s; 26.63 → 30.85 s | TTFT per depth, both arms | MEASURED | 1746 §Results "TTFT s"; 1702 §Measurements | — | rows: 1.770 / 2.054; 10.406 / 13.255; 26.629 / 30.847 |
| 52 | 17.1 → 4.4 s (3.9×) | total request time at 10k and its ratio (revised: 4.37 printed at 0.1 s) | MEASURED / INFERRED ratio | rows mean total; ratio 17.124 / 4.370 = 3.92 (1746 "3.9x") | — | rows: 17.124 / 4.370 |
| 53 | 27.1 → 16.1 s (1.7×) | total at 50k (revised from 16.06) | MEASURED / INFERRED | 27.062 / 16.065 = 1.68 | — | rows: 27.062 / 16.065 |
| 54 | 43.1 → 34.7 s (1.2×) | total at 100k (revised from 34.65) | MEASURED / INFERRED | 43.065 / 34.654 = 1.24 | — | rows: 43.065 / 34.654 |
| 55 | 1.2–3.9× | range of total-time gains | INFERRED | #52–#54 | — | recomputed |
| 56 | 1.17 and 1.71 (sessions) | KV pool ÷ 262,000 | MEASURED (log) | 1746 "KV capacity (log)" ("1.17x", "1.71x"); 305,666 / 262,000 = 1.167, 448,702 / 262,000 = 1.713 | — | recomputed |
| 57 | about half (KV pool growth) | 448,702 / 305,666 | INFERRED | = 1.468 (+46.8%) | — | recomputed |
| 58 | 1,027 / 1,297 MiB | minimum free VRAM per run | MEASURED | 1746 §Results "Min free MiB" | — | read |
| 59 | 279 / 180 MiB | peak GTT per run | MEASURED | 1746 §Results "Peak GTT MiB" | — | read |
| 60 | 168 s / 399 s | boot to ready, `EMULATION` / `triton_unfused` (revised: `EMULATION` was "not recorded") | MEASURED (launcher `up_after_s`) | `git show 19fa7c6:bench/runs/2026-11-04-1557-35b-perf-10k-50k-100k/{dflash-k7,dflash-unfused}/cmdline.txt` (`up_after_s=168`, `399`); 1746 "Boot" column 399 | — | read in git; caveat printed (revise pass 2): includes any compilation the persistent compile cache (mounted identically in both runs) did not already hold, not recorded per boot, so not a backend cost |
| 61 | about 1 GiB short of full (heading) | VRAM headroom left in both runs | INFERRED | 32,624 − 31,597 = 1,027 MiB; 32,624 − 31,327 = 1,297 MiB (#58) | — | recomputed |
| 62 | "110–170 tok/s" | 1630's realistic target | quoted (INFERRED in source) | 1630 §Summary row "Is 200 t/s realistic?" | — | read |
| 63 | ~27 ms, ~5.4 tokens per step, 2.95 | 1702's arithmetic for 200 tok/s | INFERRED | 1702 §Why 2x remains unlikely on Sly; 200 × 0.027 = 5.4 | — | recomputed |
| 64 | 219.8 / 205.0 / 174.5 tok/s | Ornith 1.5 w4a8 on native Radiance 1.16.0, MTP 3, decode, mean of 3 client-clock rates computed per request from the MEASURED rows, (gen_tokens − 1) ÷ (total_s − ttft_s); not a field the probe stored | INFERRED (computed from MEASURED rows; same tag as figure F5, owner decision 2026-11-24, notes.md item 10) | 1746 §Results row "Ornith 1.5 w4a8, Radiance"; ORN labels `ornith15-w4a8-{10000,50000,100000}` | quotable; model and engine change together (stated) | rows recomputed with the client-clock definition (gen−1)/(total−ttft): 219.76 / 204.96 / 174.54; the rows' `decode_tok_s` field (Radiance server timing) gives 219.93 / 205.40 / 175.17 — see notes.md |
| 65 | 13,059 / 8,029 / 5,301 tok/s | Ornith prefill, mean of per-request client-clock prefill (prompt ÷ TTFT) computed from the MEASURED rows; not a field the probe stored | INFERRED (computed from MEASURED rows; tagged like #64 so one sentence carries one tag, owner decision 2026-11-24 item 10 applied by the writer) | 1746 §Results; ORN `ornith15-w4a8-{10000,50000,100000}` | — | rows: mean of per-request prompt ÷ TTFT = 13,059.4 / 8,029.3 / 5,300.7, matches 1746 (revised: the draft computed mean prompt ÷ mean TTFT, 8,027.1, and wrongly flagged a gap) |
| 66 | 3 (tokens per step proposed, MTP) | MTP K | MEASURED (config) | 1746 §Recommended config `--num-speculative-tokens 3` | — | read |

## Why it happens

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 67 | 2048, 512, 256, 40 | hidden size, expert width, experts, layers | CLAIMED (model `config.json`) | 1630 §2 "Cost model" header | — | read |
| 68 | 64.4 GB | BF16 written by dequantization per forward, 40 layers | INFERRED | 1630 §2 table (1.61 GB/layer × 40) | — | recomputed 1.61 × 40 = 64.4 |
| 69 | ~17.1 GB | packed weights + scales read | INFERRED | 1630 §2 table | — | read |
| 70 | ~14.5 GB; ~57 of 256; 22% | GEMM bytes; distinct experts touched by 8 verify rows | INFERRED | 1630 §2 table and §6 (256 × (1 − (1 − 8/256)^8) ≈ 57) | — | recomputed 256 × (1 − (248/256)^8) = 57.4 |
| 71 | 640 GB/s | R9700 memory bandwidth | CLAIMED (press listings: Tom's Hardware, HotHardware) | 1630 §2 | quotable as CLAIMED (skeleton outline 2) | read; Tier-2 source, see notes.md |
| 72 | ~150 ms | 96 GB at 640 GB/s at 100% efficiency | INFERRED | 1630 §2 table; 96 / 640 = 0.150 s | — | recomputed |
| 73 | ~173 ms | measured step at 10k | INFERRED | #17 | quotable | — |
| 74 | 15.4–16.6 tok/s; 5,739 tok/s | the two corollaries (flat decode, fast prefill) | MEASURED | #1, #13 | — | — |
| 75 | 40–60 ms; 40–80 tok/s | 1630's prediction for the flag | INFERRED (prediction) | 1630 §8 row 1 | quotable (skeleton outline 2: "predicted 40–80") | read |
| 76 | ~27 ms; ~44 ms | step time at 10k and 100k with the flag | INFERRED | #17, #19 | — | — |
| 77 | 4.2× vs 6.6× | narrowing ratio | INFERRED | #3, #5 | — | — |

## Where the flag loses, other defaults, limits, recommendation

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 78 | 1.77 → 2.05 s; 26.63 → 30.85 s | TTFT pairs at 10k, 100k | MEASURED | #51 | — | — |
| 79 | 43.1 → 34.7 s, 1.2× | total at 100k | MEASURED / INFERRED | #54 | — | — |
| 80 | 110.2 at 10k (best) | best Qwen decode with the flag | MEASURED | #2 | quotable | — |
| 81 | three boots (Ornith MXFP4 MTP) | one boot each on `triton_unfused`, `triton`, `aiter` | MEASURED | 1746 Consequences 9; KI §MTP | do not claim MTP on it (honoured: only the failure is reported) | read |
| 82 | 65,381 tokens (window 36,864) | fp8 KV null, pair 1 | MEASURED (boot log) | 0912 §Finding A2 table (c1 vs c4 rerun); the skeleton cites "A3", the numbers are in A2 | quotable | read |
| 83 | 138,416 tokens (window 114,688) | fp8 KV null, pair 2 | MEASURED (boot log) | 0912 §Finding A2 (w1 rerun vs w2) | quotable | read |
| 84 | 0.9.3, vLLM 0.27.1 | image of the fp8 KV runs | MEASURED (header) | 0912 header | — | read |
| 85 | 48 of 64 layers | Gated DeltaNet share in the 27B hybrid | CLAIMED (model config) | 0912 §Finding A2 "Why" | — | read |
| 86 | 30 and 10 layers | linear vs full attention layers in the 35B | CLAIMED (model config) | PROF header "hybrid 40 layers (10 full-attn + 30 linear-attn)" | — | read |
| 87 | 96 (MiB default headroom) | Radiance `--gpu-headroom-mib` default | MEASURED (config) | 1746 Legend; KI §headroom | quotable | read |
| 88 | 232.52 MiB free at load | Radiance boot log | MEASURED | 1746 Consequences 6; KI §headroom | quotable | read |
| 89 | 113 MiB free at peak; 32,511 of 32,624 MiB | sampled peak | MEASURED | 1746 §Results (Ornith row: 32,511 peak, 113 min free); KI | quotable | read |
| 90 | about 7 minutes | probe end → Chrome crash | MEASURED (timestamps) | 1746 Consequences 6 | quotable (cause INFERRED, stated) | read |
| 91 | about 9.6 GiB | RAM available after the probe | MEASURED | 1746 Consequences 6 | — | read |
| 92 | 11.37 GiB → about 9.5 GiB | KV shrink with 2048 MiB headroom | INFERRED | 1746 §Recommended config; KI | — | read |
| 93 | 2048 (MiB) | suggested headroom | config suggestion | 1746 §Recommended config | — | read |
| 94 | 17*23, 391, 300-token limit | sanity prompt, its reasoning result, its token cap | MEASURED | `RUN/dflash-unfused/sanity.json` (prompt, `finish_reason: length`, `completion_tokens: 300`, reasoning reaches 391 and `[::-1]`); SCR perf3.sh `max_tokens 300`; 1702 §Caveats | — | read |
| 95 | four depths (rule) | minimum depths for a fit | repo rule | CLAUDE.md iron rule 16 | — | read |
| 96 | 110.2 → 67.3 (10k → 100k) | `triton_unfused` decode fall | MEASURED | #2 | — | — |
| 97 | 200k-token session | example of a deeper session | illustrative, no number claimed | — | — | not a measurement; no value attached |
| 98 | 1.2–3.9× | measured total-time gains | INFERRED | #55 | — | — |
| 99 | 6.6× and 4.2× | as #3, #5 | INFERRED | — | — | — |
| 100 | at least 1,027 MiB; 279 MiB; no fault lines | shared-desktop checks | MEASURED | #58, #59; `RUN/*/spec.txt` `non_bundler_fault_lines=0` | — | read |
| 101 | 110.2 instead of 16.6; 67.3 instead of 15.8 | recommendation's expectation | MEASURED | #1, #2 | quotable | — |
| 102 | 13.7–21.5% | as #9 | INFERRED | — | — | — |

## Appendices

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 103 | Appendix A, all 18 rows (prompt tokens, TTFT, total, prefill, decode) | per-request values | MEASURED | K7, UNF `kind=request` rows, copied verbatim | — | printed with `python3` from the files on 2026-11-24 and compared cell by cell |
| 104 | (removed) 14.22 as the Appendix A median example | revised: the Appendix A note no longer prints the p50; 14.22 now appears only as one request in the spread paragraph and Appendix A (#50) | — | — | — | — |
| 105 | 807, 5,649, 1,518 (26.9%) | `EMULATION` counters | MEASURED | `RUN/dflash-k7/spec.txt`; 1630 §7 (26.9%) | — | 1518 / 5649 = 26.87% |
| 106 | 888, 6,216, 1,734 (27.9%), 482,494, 0 | `triton_unfused` counters | MEASURED | `RUN/dflash-unfused/spec.txt`; 1702 §Measurements (27.9%) | — | 1734 / 6216 = 27.90% |
| 107 | 8010, 262000, 1, 0.93, 32, 1200, 1500 | launcher/probe parameters (port, ctx, seqs, util, watchdog MiB, boot wait s, timeout s) | MEASURED (config) | SCR | — | read |
| 108 | engine flags (1, 0.93, 4096, 1.0, 0.95, 20, 0, 7, 2) | profile values | config, as committed 2026-11-24 | PROF | — | read; run-date state not diffed (no git in this pass) |
| 109 | Radiance command values (8000, 1, 8, 262144, 3, 2048, 1.0, 0.95, 20, 1.5) | Ornith run configuration | MEASURED (config) | 1746 §Recommended config code block | — | copied verbatim |
| 110 | about 22; 92.5; 60.5 tok/s; two R9700s | Capicua25x card figures | CLAIMED | 1746 §External comparison (model card link) | — | read |
| 111 | 228.8 tok/s; 10,323 tok/s at 24k; 215 W; Radiance 1.8.1 | keptn card figures | CLAIMED | 1746 §External comparison | — | read |
| 112 | #49446, #54202 | vLLM issue / PR numbers | CLAIMED | 1746 §External comparison | — | read |
| 113 | 8 of 256 (Appendix D) | as #33 | CLAIMED | — | — | — |
| 114 | 32 (Appendix D) | as #34 | CLAIMED | — | — | — |

## Revise pass 2026-11-24 — numbers added

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| R1 | 37 ms → 27 ms | 1702's original step time at 10k and its 17:46 correction | MEASURED (text of the report) | 1702 header "Correction (2026-11-04 17:46)": "about 27 ms per step at 10k, not 37 ms" | — | read (fact-check must-fix 1) |
| R2 | ~23 ms | `EMULATION` step left over after the ~150 ms expansion floor at 10k | INFERRED | 173 − 150 = 23 (#key-table step, #8 bandwidth floor); compared with ~27 ms `triton_unfused` step | — | recomputed; printed as arithmetic on estimates |
| R3 | about 7 / 53 / 88 tokens (revise pass 2, was 6 / 52 / 87); "about 90" (Recommendation threshold rounded up from 88) | break-even reply length at 10k / 50k / 100k | INFERRED | 1 + ΔTTFT ÷ (1/decode_EMU − 1/decode_UNF), means of rows; the 1 is the first token, which arrives with the TTFT (decode = (gen − 1) ÷ (total − TTFT)): 1 + 0.2837 ÷ 0.05101 = 6.56; 1 + 2.849 ÷ 0.05429 = 53.47; 1 + 4.218 ÷ 0.04826 = 88.39 | — | recomputed from K7/UNF rows 2026-11-24 (fact-check recheck issue 3) |
| R4 | 0.28 / 2.85 / 4.22 s | extra TTFT with the flag at 10k / 50k / 100k | INFERRED (difference of MEASURED means) | 2.054 − 1.770; 13.255 − 10.406; 30.847 − 26.629 (rows: 0.2837 / 2.849 / 4.218) | — | rows recomputed |
| R5 | about 51, 54 and 48 ms per token | decode time saved per generated token | INFERRED | 1/16.643 − 1/110.18 = 51.01 ms; 1/15.370 − 1/92.886 = 54.29 ms; 1/15.841 − 1/67.275 = 48.26 ms | — | recomputed |
| R6 | +47% | KV pool growth with the flag | INFERRED | 448,702 ÷ 305,666 = 1.468 (#20) | — | recomputed |
| R7 | about 1.6 GB per layer | per-layer BF16 expansion, in the KV-growth hypothesis | INFERRED | 1630 §2 table, 1.61 GB per layer (#68) | — | read |
| R8 | 14.4 GB; 57.4 | recomputed GEMM bytes; unrounded experts touched | INFERRED | 57.4 ÷ 256 × 64.4 = 14.44 GB; 256 × (1 − (248/256)^8) = 57.42 (#70) | — | recomputed; 1630 prints ~14.5, difference stated as rounding |
| R9 | 48 MiB | peak GTT of the 27B Sly run the same day | MEASURED | `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/gpu_peaks.json`, run `2026-11-04-1740-27b-sly-baseline/sly-27b-dflash`, `peak_gtt_mib` 48 | — | read (same file: 279 / 180 for the two quoted runs) |
| R10 | 1,027 / 1,297 MiB (free VRAM at peak, table column relabelled INFERRED) | 32,624 − peak | INFERRED (from MEASURED peaks); also MEASURED as 1746 "Min free MiB" | 32,624 − 31,597 = 1,027; 32,624 − 31,327 = 1,297 (#58) | — | recomputed |
| R11 | 110.97, 91.39, 76.31; 19.22, 14.22, 14.08; 61.15, 70.19, 70.48; 15.58, 17.07, 17.28 tok/s | per-request decode in the spread paragraph | MEASURED | Appendix A rows (#103): `dflash-unfused-50000`, `dflash-k7-100000`, `dflash-unfused-100000`, `dflash-k7-10000` reps 0–2 | #50 status for 14.22 | rows |
| R12 | about tenfold | context change 10k → 100k | INFERRED | 97,950 ÷ 10,157 = 9.6 | — | recomputed |
| R13 | 210 W card minimum; default 300 W | why the cap | MEASURED (power state logs) / CLAIMED ("card minimum") | `docs/findings/vllm/2026-10-22-1324-vllm-sly-mxfp4-depth.md` header ("card minimum"); `docs/findings/vllm/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth.md` header ("default 300 W"; "the user's choice") | — | read |
| R14 | 8 tokens per step (1 + 7) | tokens checked per verify pass | MEASURED (config) | `num_speculative_tokens 7` in the recorded command line (`git show 19fa7c6:bench/runs/2026-11-04-1557-35b-perf-10k-50k-100k/{dflash-k7,dflash-unfused}/cmdline.txt`) | — | read |
| R15 | 168 s | `EMULATION` boot to ready | MEASURED | #60 | — | — |
| R16 | 219.9 / 205.4 / 175.2 tok/s | Ornith rows' server-side `decode_tok_s` means, named as not quoted | MEASURED | ORN `kind=request` rows, field `decode_tok_s`, means 219.93 / 205.40 / 175.17 | — | rows recomputed 2026-11-24 |
| R17 | 0 / 2 / 1 / 1 / 0 / 128 / 0 / 1 / 1 / 1 / 1 / 4 / 513 / 1 / 192 (Sly env values), 0 (`HIP_VISIBLE_DEVICES`), 1 (`GPU_MAX_HW_QUEUES`, `VLLM_USE_V2_MODEL_RUNNER`), [8,16,24,32,40,48,56,64], 4096, 0.0/0.95/20/1.0, sha256:9744caf31e96…abc8, 2e19c6576db9…, 52cb554b4995… | Appendix B configuration | MEASURED (recorded command line) | `git show 19fa7c6:bench/runs/2026-11-04-1557-35b-perf-10k-50k-100k/{dflash-k7,dflash-unfused}/cmdline.txt` | — | read token by token in git 2026-11-24 |
| R18 | 2026-11-17 | date `HIP_FORCE_DEV_KERNARG=0` entered the profile | MEASURED (repo history) | `stack/serve/vllm/profiles/sly-official/_engine.env` line 9 comment "HIP_FORCE_DEV_KERNARG=0 (2026-11-17, defensive…)"; `git log -S` → commit f8c471e, 2026-11-17 | — | read; the run's absence of the variable read in git 19fa7c6 |
| R19 | ~173–187 ms; ~27 → ~44 ms | F4 title range of step times | INFERRED | key-table step rows: 2.881 ÷ 16.643 / 15.370 / 15.841 = 173.1 / 187.4 / 181.9 ms; 2.953 ÷ 110.18 / 92.886 / 67.275 = 26.8 / 31.8 / 43.9 ms | — | recomputed |
| R20 | about 6.5× shorter (article, step-time paragraph) / about 6.5-fold at 10k context (post); was "about sixfold" with no depth | step time fall at 10k | INFERRED | 173.1 ÷ 26.8 = 6.46 (unrounded 2.881/16.643 ÷ 2.953/110.18 = 173.1 ÷ 26.80) | — | recomputed; same number and condition in article and post (fact-check recheck issue 4) |

## Revise pass 2 (2026-11-24) — numbers added

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| R21 | 1 (in "1 + extra TTFT ÷ saving per token"); 1–256 (F3 caption and alt-text x range) | first token counted in the break-even; reply-length range of the F3 lines | INFERRED (definition) | decode definition (#45); R3 | — | recomputed |
| R22 | 16g; `--limit-mm-per-prompt.image 0`, `.video 0` | container shared memory; multimodal limits (Appendix B "Also set") | MEASURED (recorded command line) | `git show 19fa7c6:bench/runs/2026-11-04-1557-35b-perf-10k-50k-100k/{dflash-k7,dflash-unfused}/cmdline.txt` (`--shm-size 16g`, `--limit-mm-per-prompt.image 0`, `--limit-mm-per-prompt.video 0`; the three cache mounts and `TORCHINDUCTOR_CACHE_DIR`); both lines identical in these tokens | — | read token by token in git 2026-11-24 |
| R23 | 48 MiB (unchanged value, new condition) | 27B GTT peak, now with "ran with Chrome and PyCharm closed" | MEASURED | R9; 1746 §Methodology & caveats, bullet "Not identical across arms": "The 27B ran after the desktop restart with Chrome and PyCharm closed; the Radiance and Qwen 35B arms ran with them open" | — | read (fact-check recheck issue 2) |

## Post

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| P1 | 16.6 → 110.2 tok/s at 10k | headline pair | MEASURED | #1, #2 | quotable | — |
| P2 | 1.9.1-rocm10.1, vLLM 0.32.0, 210 W, mean of 3 | stack line | MEASURED (config) | #26, #36, #6 | — | — |
| P3 | 13.8% (alt text) | prefill change at 10k | INFERRED | #16 | — | — |
| P4 | 1080×1080 | post image size (format spec, not a measurement) | plan | plan §3 rule C13 ("1080×1350 (4:5) or 1080×1080"; was cited as C12, which is phone legibility) | — | read |
| P5 | about 6.5-fold at 10k context; 3 depths; mean of 3; 210 W; Sly 1.9.1, vLLM 0.32.0 | revised post lines | INFERRED / MEASURED (config) | R20; #6; #26; #36 | — | — |

## figures.json (2026-11-24) — written figure texts

The values the figures print are computed by `bench/core/figures.py` from the rows and checked against `expect`
(`check` exit 0; after a render, `img/values.md` lists each with its rows). This row covers the numbers in the
spec's written texts (titles, subtitles, footers, reference labels, step constants), which the tool does not compute.

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| FJ1 | F1: 16.6 → 110.2, 3, 256, 7, 262,000, 210 W (feed: 13.8%, 5,739 → 4,946, 7, 210 W, 3); F2: 3.9×, 17.1 → 4.4 s, 1.2×, 43.1 → 34.7 s, 3, 256 (the footer's 0.28 / 2.85 / 4.22 s was removed in the tool-fix pass: the F2 annotations print them, T1); F3: 7, 53, 88, 3, 256, footer formula T(n) = TTFT + (n − 1) / decode (the 1 as R21; tool-fix pass); F4: ~173–187 ms, ~27 → ~44 ms, 2.88, 2.95, 2.881, 2.953, ~150 ms (reference label), 150 ms and 640 GB/s (footer), 3; F5: 219.8 / 205.0 / 174.5, 210 W, 3 (draft tokens, #66; mean of 3, #6), ~200 tok/s, axis domain 140–240 (R26). The computed annotations (F1 6.6× / 6.0× / 4.2× and −13.8% / −21.5% / −13.7%; F3 7 / 53 / 88) carry `expect` and are listed in `img/values.md` after a render | figure titles, subtitles, footers, reference values and step_ms constants in `figures.json` | as their rows | #1, #2, #3, #6, #13, #16, #23–#26, #39, #42–#43, #52, #54, #64, #10, #71–#72, R3, R19 | as their rows | each value matched to its ledger row; computed values of the same numbers pass `expect` |

## Embed pass (2026-11-24) — rendered alt texts and captions

No number changed or added to the article's prose. The alt texts in article.md and post.md are now the rendered ones
(`img/values.md`); the numbers they newly print were already in the ledger. Caption edits added no number.

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| E1 | 6.6× (F1 alt in article.md; feed alt in post.md, "marked 6.6×") | the 10k decode ratio annotation the figure prints | INFERRED | as #3; `img/values.md` F1 annotation (110.2 / 16.6) | quotable as INFERRED | matched to #3 and to the rendered annotation text |
| E2 | 17.1 and 4.4, 27.1 and 16.1, 43.1 and 34.7 seconds (F3 alt) | measured mean 256-token request totals per backend and depth | MEASURED | as the F2 totals (FJ1; key-table rows); `img/F3-table.md` "measured total" | as their rows | matched to `img/F3-table.md` measured-total table and the F2 caption |

## Figure-review pass (2026-11-24) — numbers added or changed

Reviews: fact-check of the rendered figures (VERDICT major) and reader review of the figures (VERDICT minor).

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| R24 | Appendix A, Ornith table, all 9 rows (prompt tokens, TTFT, total; prefill and decode computed) | per-request values of the Ornith run behind Figure F5 and #64/#65 | prompt tokens, TTFT, total MEASURED; prefill (prompt ÷ TTFT) and decode ((gen_tokens − 1) ÷ (total_s − ttft_s)) INFERRED | ORN `kind=request` rows, labels `ornith15-w4a8-{10000,50000,100000}`, fields `rep`, `prompt_tokens`, `ttft_s`, `total_s`, `gen_tokens` (256 in all 9) | — | printed with `python3` from the committed file on 2026-11-24 (TTFT and total as stored, prefill to 0.1, decode to 0.01); means 219.76 / 204.96 / 174.54 and 13,059.4 / 8,029.3 / 5,300.7 reproduce #64/#65 |
| R25 | 67.3 ÷ 15.8 gives 4.26; 67.273 and 15.840; 4.247; 4.2× | the rounding note under the key table | INFERRED (arithmetic on MEASURED means) | #2, #1 unrounded: 67.2733, 15.8400; 67.2733 / 15.84 = 4.2470; 67.3 / 15.8 = 4.2595 | — | recomputed |
| R26 | 140 to 240 tok/s | Figure F5 axis range (caption and alt) | spec (`domain` [140, 240]) | `figures.json` F5 panel 0 `domain`; per-request values 157.81–226.22 (R24) lie inside | — | `figures.py check` exit 0 (a value outside the domain is a layout error) |
| R27 | 219.8 and 205.0 tok/s at 10k and 50k, 174.5 at 100k; "at 10k and 50k" (heading, post, Recommendation 5, correction section) | scope of "reached the target" | INFERRED values (#64); target CLAIMED (#10) | 1746 §Summary ("reached the target of about 200 t/s decode … at 10k depth: 219.8 t/s … Decode stays near 200 at 50k and falls to 174.5 at 100k"); #64 | quotable | read; fact-check issue 3 |
| R28 | 0.28, 2.85 and 4.22 s (F2 caption; the F2 footer no longer prints them since the tool-fix pass, see T1) | extra prompt time with the flag | INFERRED | as R4 | — | — |
| R29 | 6.0× at 50k, 4.2× at 100k, 13.8% / 21.5% / 13.7% (F1 caption); 6.0×, 4.2×, −13.8%, −21.5%, −13.7% (F1 alt) | F1 annotations, newly drawn at every depth | INFERRED | #4, #5, #16; computed by `figures.py` (`ratio`, `pct_change` of the unrounded means) with `expect` | — | `figures.py check` exit 0, 18 F1 expect matches |

## Tool-fix pass (2026-11-24) — numbers added to the figures

`bench/core/figures.py` gained `stacked_split` annotations. No number in the article's prose changed; the F1 `expect`
values for the prefill changes are now written with a true minus (same numbers).

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| T1 | +0.28 s / +2.85 s / +4.22 s (F2 annotations, "… prompt time with the flag (INFERRED)"); +0.28, +2.85 and +4.22 seconds (F2 alt text in article.md and `figures.json`) | the flag's extra prompt time at 10k / 50k / 100k, printed under each `triton_unfused` bar | INFERRED (difference of MEASURED means) | as R4: mean `ttft_s` of `kind=request` rows, `dflash-unfused-{10000,50000,100000}` minus `dflash-k7-{10000,50000,100000}`: 2.0538 − 1.7701 = 0.2837; 13.2546 − 10.4056 = 2.8490; 30.8467 − 26.6287 = 4.2180 | — | `figures.py check` exit 0, F2 annotations[0–2] derived `difference` match `expect` "+0.28 s", "+2.85 s", "+4.22 s"; means taken from the F3 rate_model lines of the same check (TTFT 1.77007 / 10.4056 / 26.6287 and 2.05377 / 13.2546 / 30.8467) |
