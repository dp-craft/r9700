# Number ledger: s5-4 "One vLLM flag" (version 3, rewrite and revise 2026-12-03)

Written fresh for version 3. Every source location below was opened again on 2026-12-03; the request rows were
recomputed with `python3 docs/articles.py stat <file> --field <f> --where kind=request --group label` and a short
`python3` pass over the same rows for the derived values. The ledger of versions 1 and 2 is in git
(`git show ae2896e:docs/articles/s5-4-one-vllm-flag-moe-decode-gap/sources.md`).

**Revise pass, 2026-12-03 (after the fact-check and the reader review).** Changed: row 6 (the range is 14 to 21%, not 22), rows 7, 19, 20, 22, 30, 31, 33, 36, 37, 38, 64, 70, 90 and 95 (wording or place of use). Added: rows 48 to 53 and 72 to 74. Every location cited in a changed or added row was opened again in this pass.

**Abbreviations.**
`FIND` = `docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md` ·
`RES1` = `docs/research/vllm/2026-11-04-1630-qwen35-35b-a3b-vllm-rocm-decode-gap.md` ·
`RES2` = `docs/research/vllm/2026-11-04-1702-qwen35-35b-a3b-radiance-config-alternatives.md` ·
`KI` = `docs/guides/vllm/known-issues.md` · `SET` = `docs/guides/vllm/settings.md` ·
`RUN` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/` ·
`K7` = `RUN/dflash-k7/results.jsonl` (default backend) · `UNF` = `RUN/dflash-unfused/results.jsonl` (the flag) ·
`NOS` = `RUN/nospec/results.jsonl` · `NOSU` = `RUN/nospec-unfused/results.jsonl` · `MTP` = `RUN/mtp-k4/results.jsonl` ·
`ORN` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl` ·
`SCR` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/scripts/2026-11-04-1557-35b-perf-10k-50k-100k/perf3.sh` ·
`CMD` = `git show 19fa7c6:bench/runs/2026-11-04-1557-35b-perf-10k-50k-100k/{dflash-k7,dflash-unfused}/cmdline.txt` (the recorded command lines) ·
`PROF` = `git show b221de7:stack/serve/vllm/profiles/sly-amd/qwen35-35b-a3b-mxfp4.env` and `…-dflash.env` (the profile at the run date).
`ORS` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1802-ornith15-sly-dflash/ornith-k3-s8/results.jsonl` (Ornith 1.5 MXFP4 on the vLLM image, with the flag) · `NSAN` and `DSAN` = `RUN/nospec-unfused/sanity.json` and `RUN/dflash-unfused/sanity.json`.
Skeleton status = the Key-numbers table of `docs/analysis/series-s5-vllm-radiance.md`, section S5.4 ("—" = not in that
table; read in a cited source section or committed row).

Versions inside identifiers (image tags, digests, revisions, 35B-A3B, Qwen3.5, gfx1201, kernel 7.0.0-38, vLLM 0.32.0,
Sly 1.9.1, Radiance 1.16.0) are not ledgered as numbers; their sources are rows 40 to 42.

## Story

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 1 | 16.6 / 15.4 / 15.8 tok/s | default backend decode at 10k / 50k / 100k, mean of 3 requests | MEASURED | K7 labels `dflash-k7-{10000,50000,100000}`, field `decode_tok_s`; FIND §Results | quotable | stat: 16.64 / 15.37 / 15.84 |
| 2 | 110.2 / 92.9 / 67.3 tok/s | decode with the flag, mean of 3 | MEASURED | UNF labels `dflash-unfused-{10000,50000,100000}`; FIND §Results | quotable | stat: 110.2 / 92.89 / 67.27 |
| 3 | about 16 tok/s (also "about 16 tokens per second") | rounded form of row 1 (15.4 to 16.6) | MEASURED, rounded | row 1; KI §EMULATION "about 16 tok/s" | quotable | rounds 16.64 / 15.37 / 15.84 |
| 4 | between 67 and 110 tok/s | rounded form of row 2's range: 67.3 at 100k, 110.2 at 10k | MEASURED, rounded | row 2 | quotable | rounds 67.27 and 110.17 |
| 5 | 6.6 times / 6.0 / 4.2 times (also 6.6×, 6.0×, 4.2× in figure texts) | decode ratio, flag ÷ default, at 10k / 50k / 100k | INFERRED | unrounded means 110.167 ÷ 16.643 = 6.62; 92.890 ÷ 15.370 = 6.04; 67.273 ÷ 15.840 = 4.247 (FIND §What moved the needle prints "4.3x" for 100k from the rounded means: 67.3 ÷ 15.8 = 4.26; see notes) | 6.6 quotable as INFERRED | recomputed; `figures.py check` annotations match |
| 6 | 14 to 21% slower (story, short version) | prefill change with the flag, rounded range of row 7 | INFERRED, rounded | row 7: −13.82 and −13.67 round to 14; −21.496 rounds to 21 (FIND §What moved the needle prints −14% / −21% / −14%; SET prints "14–21%"; the skeleton prints "−14–21 %"). The rewrite pass printed 22, a double rounding of the already rounded −21.5; corrected in the revise pass | cost row quotable | recomputed from the unrounded means: (3,721.367 − 4,740.367) ÷ 4,740.367 = −21.496% |
| 7 | 13.8, 21.5 and 13.7 percent (Figure 1 alt; figure annotations −13.8%, −21.5%, −13.7%; post alt 13.8) | prefill change at 10k / 50k / 100k, one decimal | INFERRED | (4,946.1 − 5,739.2) ÷ 5,739.2 = −13.82%; (3,721.367 − 4,740.367) ÷ 4,740.367 = −21.496%, which is −21.5 at one decimal and 21 as an integer (row 6); (3,175.5 − 3,678.5) ÷ 3,678.5 = −13.67% | — | recomputed; `figures.py check` |
| 8 | 5,739 / 4,740 / 3,679 and 4,946 / 3,721 / 3,175 tok/s | prefill means, default and flag | MEASURED | K7, UNF field `prefill_tok_s`; FIND §Results | — | stat: 5739 / 4740 / 3678.5 (printed half up) and 4946 / 3721 / 3175 |
| 9 | 10k, 50k, 100k | nominal context depths (prompt files `codereview-{10000,50000,100000}`) | MEASURED (fixture names) | SCR; FIND §Methodology | quotable | read |
| 10 | 35 billion; about 3 billion (also "3 billion active parameters") | total and active parameters per token | CLAIMED (model naming) | model name `Qwen3.5-35B-A3B`; PROF header "256 experts x top-8" | — | read; no model card fetched (notes) |
| 11 | 256 experts; 8 of 256; 40 layers | experts per layer, routed per token, layers | CLAIMED (model config) | PROF header ("hybrid 40 layers", "256 experts x top-8"); RES1 §2 cost model | — | read 2026-12-03 |
| 12 | 32 GB | card memory class | CLAIMED (product spec) | CLAUDE.md fixpoints | — | read |
| 13 | five configurations; 45 timed requests | vLLM runs of this model that day and their request rows | MEASURED (row count) | K7, UNF, NOS, NOSU, MTP: 3 `kind=request` rows per label, 3 labels per file, 5 files = 45 | — | stat: n=3 for all 15 labels |
| 14 | about ten times | context growth 10k to 100k | INFERRED | 97,950 ÷ 10,157 = 9.6 (row 44) | — | recomputed |
| 15 | about 96 GB | memory traffic per decode step, default backend | INFERRED (estimate) | RES1 §2 cost model, "Total per forward ~96 GB": 64.4 + 17.1 + 14.5 = 96.0 | quotable (outline 2) | recomputed |
| 16 | 640 GB/s | the card's listed memory bandwidth | CLAIMED (press listings: Tom's Hardware, HotHardware) | RES1 §2 | quotable as CLAIMED | read; Tier-2 source (notes, OWNER item 4) |
| 17 | about 150 ms | 96 GB at 640 GB/s | INFERRED | 96 ÷ 640 = 0.150 s; RES1 §2 table | — | recomputed |
| 18 | about 173 ms; about 27 ms (also 173, 187, 182 and 27, 32, 44 milliseconds in the Figure 4 alt) | derived time per decode step, default and flag, at 10k / 50k / 100k | INFERRED | tokens per step ÷ mean decode: 2.881 ÷ 16.643 / 15.370 / 15.840 = 173.1 / 187.4 / 181.9 ms; 2.953 ÷ 110.167 / 92.890 / 67.273 = 26.8 / 31.8 / 43.9 ms; FIND "Tokens per step" table | 173 and 27 quotable | recomputed; `figures.py check` F4 |
| 19 | 40 to 60 ms (story section 2, Figure 3 node); 40 to 80 tok/s (story section 3) | my prediction for the flag before the test: the step time, and the decode rate that step time gives with the drafter ("at accept 2.9") | INFERRED (a prediction, quoted) | RES1 §8 experiment 1: "step time falls from ~180 ms toward 40-60 ms; decode 40-80 t/s at accept 2.9" | quotable (outline 2) | read again 2026-12-03; the rate is now quoted only beside the drafter test it was made for (fact-check issue 5) |
| 48 | 17 to 25 tok/s | what the predicted 40 to 60 ms step means without a drafter (one token per step) | INFERRED | 1000 ÷ 60 = 16.7, 1000 ÷ 40 = 25.0 (row 19) | — | computed in the revise pass |
| 20 | 8.7, against 6.2 (story); 6.2 vs 8.7 tok/s (Figure 3 node); 6.2 / 6.1 / 6.0 and 8.7 / 8.6 / 9.0 (Appendix D) | decode without a drafter, default and flag, mean of 3; runs with no captured graph | MEASURED | NOS labels `nospec-*`, NOSU labels `nospec-unfused-*`; RES2 §Measurements; KI §EMULATION "trap" | do not claim backend cost from them (honoured: stated each time; the sentence that blamed launch overhead is removed, fact-check issue 2) | stat: 6.213 / 6.083 / 5.99 and 8.683 / 8.607 / 9.03 |
| 21 | 16.8 / 14.9 / 12.5 tok/s; 4 draft tokens | decode with the built-in draft head on the default backend, mean of 3; no captured graph | MEASURED | MTP labels `mtp-k4-*`; RES2 §Measurements | as row 20 | stat: 16.83 / 14.9 / 12.53 |
| 22 | 8 tokens (a drafter step); "starts at 8 tokens per step" | 1 + 7 draft tokens checked per step; first graph capture size | MEASURED (config) | CMD: `num_speculative_tokens 7`, `cudagraph_capture_sizes [8,16,24,32,40,48,56,64]` | — | read 2026-12-03; the link to the missing graphs is the writer's guess, printed as "a guess, and not a strong one" (notes, OWNER item 3) |
| 23 | 2.88 and 2.95 | tokens per step over each whole run | INFERRED from MEASURED counters | `RUN/dflash-k7/spec.txt`: 1 + 1,518 ÷ 807 = 2.881; `RUN/dflash-unfused/spec.txt`: 1 + 1,734 ÷ 888 = 2.953 | — | recomputed |
| 24 | 76 to 111 tok/s | range of the three requests at 50k with the flag | MEASURED, rounded | UNF `dflash-unfused-50000`: 110.97, 91.39, 76.31 | — | stat min 76.31, max 110.97 |
| 25 | 256-token reply; 256 generated tokens | tokens generated per request | MEASURED | `gen_tokens` = 256 in all 18 K7/UNF rows and all 9 ORN rows; SCR `--max-tokens 256` | quotable (condition) | rows checked |
| 26 | 17.1 s to 4.4 s; 27.1 and 16.1; 43.1 s to 34.7 s | whole-request time at 10k / 50k / 100k, default and flag, mean of 3 | MEASURED | K7, UNF field `total_s` | — | stat: 17.12 / 27.06 / 43.06 and 4.37 / 16.06 / 34.65 |
| 27 | 3.9× and 1.2× (Figure 5 title) | whole-request ratio at 10k and 100k | INFERRED | 17.124 ÷ 4.370 = 3.92; 43.065 ÷ 34.654 = 1.24 | — | recomputed |
| 28 | 0.28, 2.85 and 4.22 seconds | extra time to first token with the flag | INFERRED (difference of MEASURED means) | mean `ttft_s`: 2.0538 − 1.7701 = 0.284; 13.2546 − 10.4056 = 2.849; 30.8467 − 26.6287 = 4.218 | — | recomputed; `figures.py check` F5 annotations |
| 29 | about 7, 53 and 88 tokens; "about 90 tokens" (decision table, 88 rounded up) | reply length from which the flag is ahead on a cold request | INFERRED (estimate, constant decode rate) | 1 + extra TTFT ÷ (1/decode default − 1/decode flag): 6.56 / 53.47 / 88.39 | — | recomputed; `figures.py check` F7 crossings |
| 30 | 305,666 to 448,702 tokens (How I measured, Memory) | KV cache pool at boot, default and flag | MEASURED (server log) | FIND "KV capacity (log)" table; SET §`--moe-backend triton_unfused` | quotable | read in both; moved out of the story in the revise pass (reader issue 15) |
| 31 | 47%; 262,000-token window | growth of the KV pool; the serving window both pools exceed | INFERRED; MEASURED (config) | 448,702 ÷ 305,666 = 1.468; CMD `--max-model-len 262000` (305,666 > 262,000, so one full request fits either pool) | — | recomputed |
| 32 | about 200 tok/s; 200 | my decode goal for a 35B, a stopping point and not a limit of the card (owner decision 2026-11-24) | CLAIMED (the owner's target) | FIND §Summary ("the target of about 200 t/s decode"); RES1 §1 | quotable (outline 5) | read |
| 33 | 5.4 tokens per step | what 200 tok/s would need at about 27 ms per step, "in the form I corrected later" | INFERRED | 200 × 0.027 = 5.4; RES2 §Why 2x remains unlikely (corrected values). RES2's correction box: the report first used 37 ms per step, corrected to 27 ms on 2026-11-04 17:46 | — | recomputed; the text no longer attributes the corrected sum to the original verdict (fact-check issue 14) |
| 34 | 219.8 / 205.0 / 174.5 tok/s | Ornith 1.5 on native Radiance, decode, mean of 3 client-clock rates (generated − 1) ÷ (total − TTFT) | INFERRED (computed from MEASURED rows; owner decision 2026-11-24) | ORN labels `ornith15-w4a8-{10000,50000,100000}`, fields `gen_tokens`, `ttft_s`, `total_s`; FIND §Results | quotable; model and engine change together (stated) | recomputed: 219.76 / 204.96 / 174.54; `figures.py check` F6 |
| 35 | nine requests; axis from 140 to 240 | Figure 6 alt: rows drawn and the axis range | MEASURED (row count) / spec | ORN 9 request rows; `figures.json` F6 `domain` [140, 240] | — | per-request values 157.81 to 226.22 lie inside |
| 36 | 113 MiB; default of 96; about 7 minutes (Appendix D; pointer in How I measured) | free VRAM at the sampled peak of the Radiance run; default `--gpu-headroom-mib`; time from the end of the probe to the desktop crash | MEASURED (cause of the crash INFERRED from timing) | FIND §Results (Ornith row, "Min free MiB" 113), Legend ("Default 96"), consequence 6 ("about 7 minutes after the probe ended, with the server idle"; "a system RAM cause is not formally excluded"); KI §headroom | quotable | read again 2026-12-03; moved from the story to Appendix D (reader issue 17) |
| 37 | 300-token limit; one short prompt on each run with the flag | the only output check: a smoke test on both flag runs | MEASURED | NSAN and DSAN: both `finish_reason: length`, `completion_tokens: 300`, `content: null`; SCR line 22 (`max_tokens 300`); RES2 §Caveats ("with both unfused arms") | — | both files read 2026-12-03 (fact-check issue 12: the rewrite said one prompt) |
| 38 | three boots (Appendix D); "nor with two other backends" (limits) | failed loads of the built-in draft head on the Ornith MXFP4 checkpoint, one boot per backend: `triton_unfused`, `triton`, `aiter` | MEASURED | FIND consequence 9; KI §MTP | do not claim MTP on it (honoured: only the failure) | read again 2026-12-03 (fact-check issue 6: only one of the three boots used the flag) |
| 39 | 1.5 (in "Ornith 1.5") | model version in its name | identifier | `keptn/ornith-1.5-35b-a3b-w4a8` (FIND header) | — | read |
| 49 | 64 GB of copies; about 27 ms (Figure 2 caption) | why the flag path cannot be doing the full unpack: writing the 16-bit copies alone would take longer than the whole derived step | INFERRED | row 65 (64.4 GB written per step, rounded to 64) ÷ row 16 (640 GB/s) = about 100 ms, against about 27 ms (row 18) | — | computed in the revise pass (fact-check issue 4) |
| 50 | 95.2 tok/s at 10k (What to run); 95.2 / 71.0 / 66.5 tok/s, 3 draft tokens, mean of 3 (Appendix D) | decode of a second checkpoint, `Capicua25x/Ornith-1.5-35B-A3B-MXFP4-Quark-RDNA4`, on the same vLLM image with the flag and a DFlash drafter; no default-backend run exists for it | MEASURED | ORS labels `ornith-k3-s8-{10000,50000,100000}`, field `decode_tok_s`; FIND §Results (row "Ornith 1.5 MXFP4, Sly, `triton_unfused`", DFlash K=3) | — (not in the Key-numbers table; read in the committed rows and the cited section) | stat 2026-12-03: 95.2 / 70.99 / 66.5, n=3 each |
| 51 | two (kernels ranked ahead of `EMULATION`): one gated on `gfx950`, one on CUDA | the backends vLLM tries before `EMULATION` for a checkpoint with 4-bit weights and 4-bit activations | CLAIMED from a code reading (MEASURED by reading the image) | RES1 §2 selection chain, steps 2 and 3 (`_filter_by_activation` returns the 4-bit-activation backends and EMULATION ahead of every BF16-activation backend; candidates before it are `AITER_MXFP4_MXFP4` and `CUTLASS_MXFP4_MXFP4`); §3 table (`rocm_aiter_moe.py:504` gfx950 only; `cutlass_moe.py:716` CUDA) | — | read again 2026-12-03 (fact-check issue 3) |
| 52 | issue 49446 (Appendix D); the code comment `TRITON_UNFUSED has bug with MTP support` (limits, Appendix D) | vLLM's own comment on the flag's backend and the built-in draft head; the open upstream issue | CLAIMED (vLLM source and issue tracker) | KI §MTP "not the same as" (`oracle/mxfp4.py`:403, :442; #49446 fetched via the GitHub API 2026-12-03 by the fact-check: open, a feature request to re-enable the backend, which was removed from the automatic selection list with this comment; symptom undocumented); RES2 §Caveats; RES1 §3 table; FIND consequence 9 (the Ornith load errors are not evidence for it) | do not claim MTP on it (honoured: the comment is quoted as a warning, with "no symptom documented") | read 2026-12-03; the issue page was not fetched |
| 53 | 4-bit activations; 16-bit floats (BF16) (What to run, short version, glossary) | the activation precision the checkpoint was quantised for, what the default backend imitates, and what the flag's backend runs | CLAIMED from the code reading and the boot log; the risk sentence ("more precise on paper", "answers can differ") is INFERRED | RES1 §2 step 1 (scheme `w_mxfp4_a_mxfp4`) and the EMULATION paragraph ("fake quant-dequant of the activations"); RES2 §Caveats (log line "Falling back to 'TRITON_UNFUSED' with BF16 activations"; "not the exact arithmetic the checkpoint was quantized for"); FIND consequence 1 ("Quality effect unmeasured") | do not claim correctness (honoured) | read 2026-12-03 |

## How I measured, Reproduce

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 40 | 32,624 MiB; 210 W; 31 GB RAM; 8 GT/s x16; kernel 7.0.0-38 | VRAM the card reports, power cap, host memory, PCIe link, kernel | MEASURED | FIND header | 210 W quotable (condition) | read |
| 41 | 3600 (Ryzen 5 3600) | host CPU | repo fixpoint | CLAUDE.md fixpoints | — | read |
| 42 | image `1.9.1-rocm10.1`, digest, vLLM 0.32.0; revisions `2e19c657`, `52cb554b`, `cfed0f8f`; Radiance 1.16.0 | versions | MEASURED (recorded) | CMD (`image_digest`, `vllm_version`, revisions); FIND header | — | read 2026-12-03 |
| 43 | 262,000; 0.93; 7 draft tokens; 3 draft tokens; temperature 1.0; 3 requests per depth; one warm-up | serving and probe settings | MEASURED (config) | CMD (`--max-model-len 262000`, `--gpu-memory-utilization 0.93`, `num_speculative_tokens 7`); SCR (`--temperature 1.0 --reps 3 --warmup`); FIND §Recommended config (`--num-speculative-tokens 3`) | quotable (conditions) | read |
| 44 | 10,157 to 10,159; 49,324 to 49,327; 97,950 to 97,953 | real prompt tokens per depth, both vLLM runs | MEASURED | K7, UNF field `prompt_tokens` | — | rows read |
| 45 | 0 cached tokens | prefix-cache hits | MEASURED | `RUN/dflash-unfused/spec.txt` (`prompt_tokens_cached_total 0.0`); RES2 §Measurements ("0 cached tokens" for both runs) | — | read |
| 46 | 219.9, 205.4 and 175.2 tok/s | the Ornith rows' stored server-side decode means, named as not quoted | MEASURED | ORN field `decode_tok_s`: 219.93 / 205.40 / 175.17 | — | recomputed |
| 47 | 31,597 MiB and 31,327 MiB | peak VRAM per run, sampled once per second | MEASURED (`vram_sampler.py`) | FIND §Results "Peak VRAM MiB"; SCR line 10 (`--interval 1`) | — | read |

## Appendices and glossary

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 60 | Appendix A, first table: 18 rows (prompt tokens, TTFT, total, prefill, decode) | every request of the two vLLM runs with the drafter | MEASURED | K7, UNF `kind=request` rows, fields `rep`, `prompt_tokens`, `ttft_s`, `total_s`, `prefill_tok_s`, `decode_tok_s` | — | printed from the files 2026-12-03 and compared cell by cell |
| 61 | Appendix A, Ornith table: 9 rows | every request of the Ornith run; prefill (prompt ÷ TTFT) and decode ((generated − 1) ÷ (total − TTFT)) computed | prompt tokens, TTFT, total MEASURED; the two rates INFERRED | ORN `kind=request` rows | — | recomputed 2026-12-03; the stored fields differ (row 46) |
| 62 | 807, 5,649, 1,518 (26.9%); 888, 6,216, 1,734 (27.9%); 1 + 1,518 ÷ 807 = 2.88; 1 + 1,734 ÷ 888 = 2.95 | server draft counters per run and tokens per step | MEASURED counters; ratios INFERRED | `RUN/dflash-k7/spec.txt`, `RUN/dflash-unfused/spec.txt` | — | 1518 ÷ 5649 = 26.87%; 1734 ÷ 6216 = 27.90% |
| 63 | 13,059 / 8,029 / 5,301 tok/s | Ornith prefill, mean of per-request prompt ÷ TTFT | INFERRED (computed from MEASURED rows) | ORN; FIND §Results | — | recomputed: 13,059.4 / 8,029.3 / 5,300.7 |
| 64 | Appendix B values outside code: 2026-11-04, 2026-11-17, 17*23, 300, 0.2, 391; prompt-file sizes 10000 and 50000 and 100000 | run date; date the profile gained the variable; smoke-test prompt, its token limit, temperature and the value both reasoning traces reached | MEASURED (recorded) | CMD (`started_utc=2026-11-04`); `stack/serve/vllm/profiles/sly-official/_engine.env` (comment "HIP_FORCE_DEV_KERNARG=0 (2026-11-17 …"); SCR line 22; NSAN and DSAN (both reach 391; only DSAN reaches `s[::-1]`) | — | both files read 2026-12-03; every flag and variable in Appendix B compared with CMD in the rewrite pass |
| 65 | 2048, 512; 1.61 GB; 64.4 GB; about 17.1 GB; about 14.5 GB; about 57 of the 256 (22%) | cost estimate lines | INFERRED (arithmetic on `config.json` dimensions) | RES1 §2 cost model table; §6 (256 × (1 − (1 − 8/256)^8) = 57.4) | — | 1.61 × 40 = 64.4; 57.4 ÷ 256 = 22% |
| 66 | about 3.9 GB | expert bytes a path reading only the routed experts would move per 8-token step | INFERRED | RES1 §6 ("Expert bytes rise ~7x to ~3.9 GB") | — | read |
| 67 | 51, 54, 48 ms | time saved per generated token after the first | INFERRED | 1/16.643 − 1/110.18 = 51.0 ms; 1/15.370 − 1/92.886 = 54.3 ms; 1/15.841 − 1/67.275 = 48.3 ms (client-clock decode means) | — | recomputed |
| 68 | 1 to 256 tokens (Figure 7 alt) | reply-length range of the estimate lines | spec | `figures.json` F7 `n` [1, 256] | — | `figures.py check` |
| 69 | about 22 tok/s; 92.5 tok/s; 60.5 tok/s; two R9700s | the community model card's figures | CLAIMED | FIND §External comparison (model card of `Capicua25x/Ornith-1.5-35B-A3B-MXFP4-Quark-RDNA4`) | community card is CLAIMED (stated) | read |
| 70 | 32 values; 8-bit; 16-bit; 4 bits | MXFP4 block size and scale width; BF16 width; the checkpoint's activation width | CLAIMED (format) | PROF header ("E8M0 block scales group 32"); row 53 | — | read 2026-12-03 |
| 71 | 2026-12-03 | date of this version (meta block, byline) | repo date | `date +%F` | — | — |
| 72 | stock acceptance (`RADIANCE_CACTUS_DELTA=0`) (setup table) | the drafter's acceptance rule in both vLLM runs | MEASURED (config) | CMD (`RADIANCE_CACTUS_DELTA=0`); SET §image environment ("**0** (sly-radiance: bit-exact stock acceptance)") | — | read 2026-12-03 (fact-check issue 11; the rewrite said "lossless acceptance") |
| 73 | the launcher profile defaults to `EMULATION`; the start script adds the flag (What to run) | state of the owner's own setup | repo state | FIND §Recommended config ("The `sly-amd` profile's default backend is still `EMULATION`; `qwen35_sly_dflash.sh` passes the override"); `stack/serve/vllm/retired/qwen35_sly_dflash.sh` line 40 (`EXTRA_ARGS="--moe-backend triton_unfused …"`) | — | script read 2026-12-03 (fact-check issue 7); both are archived now |
| 74 | "several times slower than the 27B" (opening, no number printed) | the comparison the opening rests on, in words because the skeleton bars a 27B reference number | INFERRED, worded | FIND §Results: the 27B on the same image and probe at 86.9 / 96.0 / 82.5 tok/s against 16.6 / 15.4 / 15.8 (5.2 to 6.2 times); the two other 27B figures in the OPEN CONFLICT note (100.2, 122.3) are higher still | 27B reference: do not quote (honoured: no figure printed) | recomputed 2026-12-03; see notes |

## Post

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 80 | 16.6 to 110.2 tok/s at 10k context | headline pair | MEASURED | rows 1, 2 | quotable | — |
| 81 | 0.32.0, 1.9.1, 210 W, 3 cold requests | setup line | MEASURED (config) | rows 40, 42, 43 | — | — |
| 82 | 16.6, 110.2, 6.6 times, 13.8 percent, 10k (alt text) | the feed image's values | MEASURED / INFERRED | rows 1, 2, 5, 7 | — | `figures.py check` F1 feed |
| 83 | 1080×1080 | post image size (a format, not a measurement) | plan | plan §3 chart rules | — | read |

## Figure texts written in `figures.json` (not computed by the tool)

The values the figures print from rows are computed by `bench/core/figures.py` and compared with `expect`
(`check` exit 0; `img/values.md` lists each with its rows). This row covers the numbers in titles, subtitles,
footers, reference labels and constants.

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 90 | F1: 4.2× to 6.6×, 3 requests, 0.32.0, 1.9.1, 210 W, 7 draft tokens, 256 (feed: 16.6 to 110.2, 10k, 13.8%); F4: 150 ms, 2.88, 2.95, 2.881, 2.953, 96 GB, 640 GB/s; F5: 3.9×, 10k, 1.2×, 100k, 256, 3; F6: 200 tok/s (reference label now "my 200 tok/s goal"), 10k, 50k, 1.16.0, 3, 210 W, domain 140 to 240; F7: 7, 10k, 88, 100k, 256, 3 | written figure texts | as their rows | rows 1, 2, 5, 7, 15 to 18, 23, 25, 27, 29, 32, 35, 40, 42, 43 | as their rows | each matched to its row; the computed twins pass `expect` |

## Mermaid diagrams

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 95 | Figure 2: 8 of 256, 256, 40; Figure 3: 40 to 60 ms, 6.2 vs 8.7, 16.6 vs 110.2 | node labels | as their rows | rows 1, 2, 11, 19, 20 | as their rows | matched; Figure 3 was redrawn in the revise pass (the nodes with 16, 40 to 80, 200 and 219.8 are gone) |
