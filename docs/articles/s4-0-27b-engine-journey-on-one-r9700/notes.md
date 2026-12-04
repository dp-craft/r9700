# Notes: s4-0 "One AMD card, one 27B model" (version 3, rewrite 2026-12-03/04)

Version 3 is a fresh rewrite to the article standard (`.claude/skills/article-write/references/article-standard.md`).
Version 2 was rejected by the owner (report prose with 15 to 21 numbers per 100 words, tables 8 to 9 columns wide, no
figure, repo codes and "we" voice). The notes of versions 1 and 2 (review round, condense log) are in git:
`git show f60ec44:docs/articles/s4-0-27b-engine-journey-on-one-r9700/notes.md`. What still binds from them is under
"Carried over" below.

## Story brief

**Reader and decision.** Someone who owns, or is about to buy, one 32 GB AMD card and wants a dense 27B coding model
that stays usable when the context is a real repository (100K tokens and more). Decision: which runtime and which
4-bit weight format to serve, and which of the popular alternatives not to spend a weekend on.

**The answer in one sentence.** One Radeon AI PRO R9700 now reads a 145K-token prompt at about 2,100 tok/s and
generates at about 80 tok/s with Qwen3.8-27B, against 28 tok/s at 32K where I started in July with Qwen3.6-27B; the
gain came from a drafter model and from kernels written for this card, two engines lost because their fast paths did
not fit this model's shape, and the fastest weight format is also the one furthest from the reference model.

**Headline numbers (seven).**

| # | number | where it comes from |
|---|---|---|
| 1 | 27.8 tok/s decode at 32K (July, Qwen3.6-27B Q4_K_M, llama.cpp Vulkan, no draft head); 55.2 with the draft head | `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl`, mean of 3 request rows, `pf-cr32000`, `pf-cr32000-mtp1` |
| 2 | 80.5 tok/s decode and 2,125 tok/s prefill at 145K (October, Qwen3.8-27B MXFP4, Sly vLLM 1.9.1, DFlash2 drafter) | `campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth/results/results.jsonl`, mean of 2 request rows, `…-cr150000` (145,120 real tokens) |
| 3 | at about 98K, same model generation: llama.cpp 35.4, first tuned vLLM 44.3, Sly vLLM with drafter 93.9 tok/s decode; prefill 637, 662, 2,416 tok/s | September rows `d100000` (two arms, n=3) and October row `…-cr100000` (n=2) |
| 4 | llama.cpp decode decays with depth (exponent −0.25, R² 0.96, 8K to 98K, as the figure tool fits it on nominal depths; the report's fit on real token counts is −0.257, 0.965) while the first tuned vLLM is flat; the lines cross near 38K | same September rows, power-law fit by the figure tool; report §2d |
| 5 | drafter on the same server: decode 33.8 to 136.6 tok/s at 8K and 17.9 to 100.5 at 136K (4.0 and 5.6 times; 2.8 and 3.7 times at 20K and 40K), prefill within 3% | `2026-10-22-1324` (`mx-cr*`) and `2026-10-22-1406` (`dx-cr*`), mean of 2 request rows |
| 6 | the relaxed draft acceptance: 65% faster per token, 2.4 times the wall time (5,337 against 2,182 s), 49% of tokens inside loops | `docs/findings/agentic/2026-10-31-0000-redhat191-sharp-w208-blind.md`, Results |
| 7 | distance from the 8-bit reference (KL divergence): 0.0079 for the Radiance 4-bit format, 0.016 for the GGUF Q4, 0.056 to 0.066 for six MXFP4 runs | `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/appendix.md`, table K1 |

**Arc.**

- *What I expected.* llama.cpp on Vulkan works out of the box on this card, so I expected to tune it and be done; and
  I expected the vendor path (ROCm) to be the fast one.
- *What happened.* The ROCm backend of llama.cpp prefilled at 8 tok/s against Vulkan's 756. Vulkan gave a solid
  baseline (prefix reuse 42.7 s to 3.1 s, draft head doubling decode), but decode fell with depth, 8-bit KV cost 12 to
  19% of prefill, and at 133K every run spilled into host memory.
- *The dead ends (September).* hipfire: fast inside a certified envelope, a silent fallback past 32,768 tokens, a
  cache that holds one conversation, and 7 of 19 boots wedged while the health check said ok. Stock vLLM 0.29: the
  default attention backend collapsed at depth, the alternative read a 32K prompt at 222 tok/s. One cause behind all
  three slow paths (two engines): a fast path gated on a model shape or a GPU that was not mine (head size 256, 24 query heads on 4 KV
  heads, gfx1201).
- *The proof.* A vLLM build with kernels for this card (vllm-radiance 0.9.3) kept decode flat from 8K to 98K and passed
  llama.cpp near 38K. Any comparison below that would have picked the wrong engine.
- *The payoff (October).* MXFP4 weights with 8-bit activations, fp8 KV and a separate drafter model on the Sly vLLM
  image: prefill about 3 times the earlier engines, decode 2.8 to 5.6 times the same server without a drafter, 80 tok/s
  at 145K in a 262K window.
- *Two traps.* A random GPU memory fault in about 12 of 21 boots, health check still answering; ten hypotheses, one
  pointer log, one environment variable. And a "faster" draft acceptance setting that made a review take 2.4 times
  longer. That second one is the "what I got wrong" moment: I chose the setting by tok/s.
- *The catch (November).* The fast format (MXFP4) sits 7 to 8 times further from the 8-bit reference than the Radiance
  4-bit format, on every engine; so the choice today is speed and memory headroom against fidelity.
- *What follows.* A decision table with three rows, two environment variables that are not optional, and the rule I
  would keep: measure at the depth you will work at.

**Figure plan.**

| figure | question it answers | form | data |
|---|---|---|---|
| Figure 1 (F1, hero) | how far did decode and prefill get, and at what depth? | `lines`, two panels, linear x (the log ticks of three series at different depths collided), three series, no fit | July rows (3 depths), September llama.cpp rows (4), October Sly 1.9.1 rows (4) |
| Figure 2 (Mermaid) | what was the path, and why was each step taken? | flowchart, top-down, about ten nodes | the stages of the skeleton |
| Figure 3 (F3) | what does 8-bit KV cost on llama.cpp? | `paired_bars`, prefill, two depths, % annotations | July rows `pf-cr32000`, `pf-cr64000` and their `-q8` twins |
| Figure 4 (Mermaid) | why did three engines lose on the same model? | flowchart: one model shape, three gated fast paths | hipfire final analysis §3.1, vLLM 0.29 report (consequences) |
| Figure 5 (F5) | which engine wins at which depth? | `lines`, decode, log x, power-law fit, crossing annotation | September rows, both arms, 4 depths, n=3 |
| Figure 6 (F6) | what does a drafter add, and what does it cost in prefill? | `paired_bars`, decode, four depths, ratio annotations | October 22 rows `mx-cr*` against `dx-cr*` |
| Figure 7 (F7) | what does the final stack do from 10K to 145K? | `lines`, two panels (prefill with fit, decode), drafter against built-in draft head | October 30 rows, both campaigns |
| table (gap, block F8) | how does hipfire's prefill fall with depth? | small table; the depth rows are not committed as labelled request rows | hipfire final analysis §3.1, §3.2 |
| table (gap, block F9) | how far is each 4-bit format from the reference? | small table in the story; the committed campaign chart in the appendix | KLD campaign, `kld-final/appendix.md` K1 |

**Parked in the appendix.** Full depth tables per stage with real token counts, TTFT and memory (A); launch
configuration and environment (B); the KLD scorecard chart with every run and the paired differences that matter (C);
the November version checks at capped clocks (D); the fault ladder (D); glossary.

**Interesting in the sources, not used or only touched (the owner can overrule).**

1. The grader fault of July (120 answers scored 24 to 33% because vitest never ran, 67 to 79% after a re-grade). Left
   out: it is the subject of the planned "When the ruler is broken" article and has nothing to do with engines.
2. The thinking budget results (cap at 1,024 to 4,096; 4,096 to 16,384 buys +0.3 points for +60 s). One sentence in
   "What to run" would be defensible; left out of the story because it is a model setting, not an engine result.
3. `--reasoning-budget 0` means "no cap" on that llama.cpp build, not "no thinking". A trap, but off the story line.
4. hipfire ties llama.cpp at 3K in / 10K out (199.4 against 202.0 s), and its n-gram draft reaches 119 tok/s on
   quoted output but 14.5 on new analysis. Used as one sentence each ("fast where certified", "speculation depends on
   the output text"), numbers left out.
5. The false regression I announced and retracted during the hipfire evaluation (a conclusion written before its
   control arm ran). A second "I was wrong"; one is enough, and the draft-acceptance one cost more.
6. vLLM 0.29 kernel profile (963 kernels per decode step, 22.9 ms idle in a 59 ms step). Good mechanism, but for an
   engine nobody should run on this card; parked.
7. On a hybrid model fp8 KV bought no extra window in vllm-radiance 0.9.3 (the recurrent-state page binds, 48 of 64
   layers), and a draft head reserves window for state rollback. Mentioned in one sentence without numbers.
8. The three different 10K decode figures for Sly (122.3 at δ 0.5 on 1.8.1, 100.2 at δ 0 temp 0.2, 86.9 at δ 0
   temp 1.0). Version 2 printed all three in the story. Kept out of the story (the story quotes one curve under one
   condition, the one the skeleton's guardrail asks for: Sly 1.9.1, stock acceptance, window 262,000). The other two
   were not re-verified in this pass and are not printed anywhere.
9. Native Radiance with the IQ4R-L-V4 file at about 98K: 74.5 tok/s decode, 1,867 tok/s prefill as the mean of the
   two request rows (the stored aggregate p50 of an n=2 label is its lower value, 74.1 and 1,855, which the KLD report
   quotes; the article uses means everywhere). KLD campaign speed rows, 512-token completions. **Used** (version 2 had missed it): it is the only depth number for the
   fidelity pick.
10. The 170K fill test (VRAM flat at 29,774 MiB to 169K tokens), the growing-conversation run (turn 8 at 131K: 15 s
    against 90 s cold) and its wall time with the drafter (184.8 to 108.3 s). The conversation result is used in one
    sentence; the fill test is in Appendix A.
11. Radiance 2.3.0 refusing fp8 KV and its slower 10K turn (−13.7%, n=1, capped clocks); Sly 1.14.1 using 2.4 GB
    less VRAM. Used briefly, as version checks, never as a headline.

## Defaults used for open decisions

- **Title.** "One AMD card, one 27B model: from 28 tok/s at 32K to 80 at 145K". It keeps version 2's pair of numbers
  because the brief names them, and the short version says in its second bullet that the two ends are different model
  generations. A title without the cross-generation pair: "A 27B model on one AMD card: 80 tok/s at 145K tokens, and
  what it took".
- **Statistic.** Every rate is the mean of a label's request rows (two or three). Reports sometimes quote the stored
  p50, which for n=2 is the lower value; where the two differ the article prints the mean and the ledger says so.
- **Depth names.** Nominal sizes in the story (8K, 98K, 136K, 145K); real token counts in Appendix A and in the figure
  footers. The fixtures named 100000, 140000 and 150000 tokenise to about 98K, 136K and 145K.
- **Fits.** The article prints the exponents the figure tool computes on nominal depths (−0.25 / R² 0.96 and the
  38K crossing in Figure 5; −0.15 / R² 0.92 in Figure 7) and gives the report's real-token fit in Appendix A. No
  projection beyond the deepest measured point is printed (the report's 262K projection of about 78 tok/s is left out).
- **Recommendation.** Three rows by need (speed, fidelity, no containers), no single winner, because the fidelity
  pick has one depth point and no task-quality comparison exists. The article does not say which one the owner runs
  daily.
- **Fault treatment.** Short (four paragraphs and an appendix ladder). The S5.4 article announces a separate article
  on the GPU memory fault, so this one gives the symptom, the clue, the fix and the limits of the proof.
- **Versions in "What to run" and "Reproduce".** The measured ones (Sly 1.9.1, window 262,000, one sequence). The
  daily launcher today pins Sly 1.14.1 and Radiance 2.3.0 with 260,000 / 2 sequences (`stack/serve/images.conf`,
  `stack/serve/27b.conf`); Appendix B says so in one sentence.
- **Disclosure and data access.** The S5.4 wording, plus "the repository is not public yet" (carried from version 2).
- **Post link.** `<ARTICLE-LINK>` as the agent file asks; version 2 had
  `https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/`.
- **Post numbers.** Two numbers with their conditions (80 tok/s at 145K, 28 tok/s at 32K); the setup line carries no
  number.

## Owner items

- OWNER: three sentences speak for your experience and are not in any report: "I expected AMD's own compute stack,
  ROCm, to be the fast path", "tok/s was what I was looking at, so I left it on" (the "what I got wrong" moment: the
  relaxed draft acceptance stayed on because it printed more tok/s), and "It took me a while to see that all of these
  were one problem". The sources show the setting was the profile default (`CACTUS_DELTA:-0.5` until 2026-11-28) and
  that the 1.8.1 numbers at 0.5 were the higher ones; that you chose it for the tok/s is my reading. Confirm or
  reword.
- OWNER: the title compares Qwen3.6-27B without a draft head (July) with Qwen3.8-27B with a drafter (October). It is
  stated in the short version, in the caption of Figure 1 and under "What I did not measure". Keep, or take the
  alternative title above.
- OWNER: should the article say what you run daily (IQ4R-L-V4 on Radiance 2.3.0 is the quality pick in
  `stack/serve/images.conf`)? Version 2 advised holding Radiance 2.3.0 back, which contradicts the promotion of
  2026-11-27; version 3 gives no advice on 2.3.0 and names its slower 10K turn as open.
- OWNER: `HIP_FORCE_DEV_KERNARG=0` is shown as one of two lines "I would not leave out", while the text admits the
  headline runs of 2026-10-30 ran without it (the `sly-official` profile had dropped it from 2026-10-24 to
  2026-11-17). If you would rather present it as optional on current images, the code comment and one sentence change.
- OWNER: story length is 2,775 words by the check's count; the standard says 1,500 to 2,500 (S5.4 has 2,542). See
  "Cut candidates".
- OWNER: Sly 1.15.1 is wired in the uncommitted work tree for the RedHat starter (2026-11-28) with no 27B
  measurement; the article does not mention it. Version 2 said "skip 1.15.1", which no measurement supports.
- OWNER: the repository link (`https://github.com/dp-craft/r9700`) and "not public yet" need your decision before
  publishing.

## Could not verify, or verified only in the first pass

- **October 30 probe temperature.** The report header gives the server default (1.0), the November table says 0.2;
  the request rows carry no temperature field. The article states no temperature for those runs.
- **The fault on later images.** "Later images did not show the fault even without the variable" rests on
  `docs/guides/vllm/settings.md` ("not seen on 1.8.1/1.9.1"); there is no boot count behind it.
- **"Top 20 tokens" in the KLD scorer.** Not found in the report sections read; left out.
- **Ubuntu 24.04** is recorded in the July reports only; the article says "Ubuntu 24.04 in July".
- **Read in the first pass (2026-12-03) and not reopened after the context cut on 2026-12-04:** the ROCm-backend
  timing lines (8.06 to 8.23 tok/s), the 133K test's decode and time per answer (46.1 tok/s, 156.9 s), the hipfire
  depth table and exponents, the hipfire short-prompt tie, the stock vLLM 0.29 row (222.4 / 14.12 / 147.3 / 292), the
  accepted-tokens-per-step values (3.69 / 2.87 / 3.98 / 3.57), the September whole-run facts (windows, MTP-3). The
  ledger marks these rows "(first pass)" where it applies. Everything else was reopened on 2026-12-04.

## Inconsistencies found: version 2 against its sources, and between sources

1. "Decode faded toward 25 to 35 tok/s at depth" for July has no source. The 133K test decoded at 46.1 tok/s with the
   draft head; 25.5 tok/s is the no-draft value at 64K. Version 3 prints both under their own conditions.
2. Version 2 missed the only depth measurement of the fidelity pick (Radiance IQ4R-L-V4 at about 98K: 74.5 tok/s
   decode, 1,867 tok/s prefill, n=2). Added.
3. Version 2 recommended holding Radiance 2.3.0 back and skipping Sly 1.15.1. `stack/serve/images.conf` and the
   2026-11-27 report promote 2.3.0, and no 27B measurement of 1.15.1 exists. Both recommendations are gone.
4. The crossing "at 40K" and the exponent −0.257: the figure tool, fitting on nominal depths, prints 38K and −0.25.
   The article prints the figure's values and gives the report's in Appendix A.
5. Version 2 mixed, in one comparison, the clean-repetition prefill of the no-drafter run (2,845 … 1,500) with
   two-request means of the drafter run. Version 3 uses two-request means on both sides in the table (2,857.7,
   2,221.6, 2,138.9, 1,501.8) and explains the two slow first requests beneath it.
6. The drafter gain: 4.0 and 5.6 times are the first and the last depth (Figure 6 annotates those two). The range
   over the four depths is 2.8 to 5.6 times (2.8 at 20K, 3.7 at 40K), which is what the short version says. (My own
   first draft of version 3 had "4 to 5.6"; corrected.)
7. Version 2 stated a temperature of 0.2 for the October 30 runs (see "Could not verify").
8. Version 2's loop counts for Sly 1.8.1 ("9 loops across 777/1,067 windows", "0/3 briefs in 3 h, 72.8%") could not
   be matched to the mechanism report (which counts 8 loop blocks); not used. The blind-review numbers (7 loop
   blocks, 49%, 21 and 16 of 38) are from the 1.9.1 review report and were reopened.
9. "68.7% attention time" and the three 10K Sly figures (122.3 / 100.2 / 86.9) were printed in the story; only 100.2
   (reopened rows) is printed now.
10. The growing-conversation numbers are easy to cross: 15,084 new tokens on 115,648 cached and 15.06 s are the last
    turn of the no-drafter run; with the drafter it is 15,737 new on 115,280 cached and 14.32 / 14.22 s (the
    prefix-cache block is coarser with a drafter). The cold comparison with the drafter is 90.83 / 90.20 s at 135,691
    / 135,692 tokens. My first pass had mixed the two runs; version 3 prints the drafter run.
11. The KV-precision line of the fidelity run: at Q6_K the 16-bit and 8-bit caches do not separate; at Q4_K_XL the
    difference is resolved and tiny, with the 8-bit cache marginally closer (+0.0009). "No cost" is right in effect; the
    appendix gives both lines.
12. "The same MXFP4 weights on two engines" would be wrong (my first draft had it): the Radiance runs used AMD's
    Quark MXFP4 build and the Sly runs the RedHat build, so the unresolved difference (−0.0032) changes pack and
    engine at once. The article says "two MXFP4 builds from two publishers".
13. The host-memory spill of the 133K test: 1,551 to 2,841 MiB is the range over all 14 configurations (27B and
    35B). The committed `gpu_peaks.json` of that campaign holds 13 rows and its 27B rows span 1,776 to 2,829 MiB; the
    report's 2,841 is not in that file. The article quotes the report's range for "every configuration".
14. Memory units: 31,797 MiB is 31.05 GiB. The article prints MiB for the peak and "about 0.8 GiB" for the 827 MiB
    left, and never converts a MiB reading to "GB" by dropping three digits.

## Conflicts between skeleton, plan and source

- The skeleton lists five engine names in its title (llama.cpp, hipfire, vLLM, Sly, Radiance); the brief counts six
  runtimes (stock vLLM 0.29 and vllm-radiance 0.9.3 are separate). The article says six.
- The skeleton's November stage is one line ("check the 11-27 report"). The article's November is the fidelity
  measurement (2026-11-09 campaign) plus the version checks as notes; the source reports decide the content.
- Guardrails of the skeleton, checked against the text: checkpoints kept apart (Qwen3.6-27B only in July; every
  later number is Qwen3.8-27B, with the quant and publisher named in "How I measured"); no quarantined row quoted
  (the default-backend vLLM row and the voided July scores are absent); the one 10K Sly number printed (100.2) has its
  conditions in the figure footer and in Appendix A5.

## Readability warnings

The check prints none (`OK: 0 errors, 0 warnings`). Story density is 3.5 numbers per 100 words (version 2: 15 to 21).

## Carried over from versions 1 and 2

- The ROCm-backend result is a dead end of one build (b9950), not a verdict on ROCm.
- The hipfire evaluation is version 0.3.0-beta on one card; the article says "certified" for the kernel envelope
  because the engine's source does.
- The fault's root cause is inferred (a pointer corrupted on its way to the GPU); the article says what was observed
  and what fixed it, and calls the proof thin.
- KL distance is closeness on short prompts, not task quality.

## Cut candidates

If the story has to come down toward 2,500 words, in this order:

1. The November version-check paragraph at the end of the fidelity section (about 55 words); Appendix D carries it.
   The "KV penalty a third time" thread and the last line of the sum-up would go with it.
2. The "What an agent really produces" paragraph on the growing conversation (about 60 words). It is the one place
   the real agentic request shape appears, so I would cut it last among these.
3. The cause paragraph under Figure 5 (about 50 words); the July section already gives the mechanism.
4. The third habit in "What to run" (llama.cpp KV advice), which repeats the July table.
5. "A depth curve for the faithful setup" under "What I did not measure"; item 3 of the sum-up says it again.
6. Appendix D's fault ladder, if the separate fault article is written first.
