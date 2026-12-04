# Notes: s4-0 "A 27B coding model on one AMD card" (version 3, rewrite 2026-12-03/04, revise 2026-12-04)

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
| 5 | drafter on the same server under stock acceptance (revise 2026-12-04): decode 19.0 to 100.2 tok/s at 10K, 19.5 to 73.9 at 50K, 19.1 to 93.9 at 98K (5.3, 3.8 and 4.9 times), prefill within 2%. The earlier pair (Sly 1.6.0, 2.8 to 5.6 times) ran under the relaxed rule and is now Appendix A4 only | `2026-10-30-1932` (`redhat-sly191-cr*`) and `2026-10-30-2232` (`…-d0-dflash-cr*`), mean of 2 request rows |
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

- **Title (owner decision 2026-12-04).** "A 27B coding model on one AMD card: 80 tok/s at 145K tokens of context": the
  end state, no before-and-after ratio, no "one 27B model" (two generations). The subtitle carries the path with its
  honest label (28 tok/s at 32K without knowing what a draft head was). The short version keeps three comparisons
  apart in a table: first day, best July setup (pessimistic pairing), like for like at 98K with a whole-request time.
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

- Settled by the owner 2026-12-04 (kept verbatim): three sentences that speak for your experience and are not in any report: "I expected AMD's own compute stack,
  ROCm, to be the fast path", "tok/s was what I was looking at, so I left it on" (the "what I got wrong" moment: the
  relaxed draft acceptance stayed on because it printed more tok/s), and "It took me a while to see that all of these
  were one problem". The sources show the setting was the profile default (`CACTUS_DELTA:-0.5` until 2026-11-28) and
  that the 1.8.1 numbers at 0.5 were the higher ones; that you chose it for the tok/s is my reading. Confirm or
  reword.
- Settled by the owner 2026-12-04: the title states the end state; the three comparisons are kept apart.
- OWNER: should the article say what you run daily (IQ4R-L-V4 on Radiance 2.3.0 is the quality pick in
  `stack/serve/images.conf`)? Version 2 advised holding Radiance 2.3.0 back, which contradicts the promotion of
  2026-11-27; version 3 gives no advice on 2.3.0 and names its slower 10K turn as open.
- OWNER: `HIP_FORCE_DEV_KERNARG=0` is shown as one of two lines "I would not leave out", while the text admits the
  headline runs of 2026-10-30 ran without it (the `sly-official` profile had dropped it from 2026-10-24 to
  2026-11-17). If you would rather present it as optional on current images, the code comment and one sentence change.
- OWNER: story length is 3,392 words of prose by the check's count after the revise (2,775 before); the standard's
  1,500 to 2,500 is a guide (owner 2026-12-04). The growth carries findings the reader review asked for: the
  comparison table with the whole-request time, the stock-acceptance drafter gain, the Radiance family note, the
  real-review decode rate, and the Radiance and llama.cpp details in "What to run". See "Cut candidates".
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

If the story has to come down toward 2,500 words, in this order (revised 2026-12-04; the November version-check
paragraph already moved to Appendix D):

1. The Radiance and llama.cpp paragraphs under "What to run" (about 130 words) could shrink to one sentence each,
   with the details in the setup table.
2. The side note on the Radiance names (about 75 words), if the glossary entry is enough.
3. "What an agent really produces" (about 55 words). It is the one place the growing conversation appears.
4. The third habit in "What to run" (llama.cpp KV advice), which repeats the July table.
5. "A depth curve for the faithful setup" under "What I did not measure"; the sum-up says it again.
6. Appendix D's fault ladder, if the separate fault article is written first.

From the reader review's cut list (file 16), not applied: the campaign folder list in Appendix B (about 120 words;
kept for the verifying reader, useful once the repository is public); Appendix C's campaign chart (kept with a fuller
caption, because no tool-rendered replacement exists).

## Revise 2026-12-04 (reader review file 16, traces 17 and 18, owner decisions 1 and 2)

**Owner items added.**

- OWNER: Figure 6 and "2.8 to 5.6 times" of version 3 were measured under the relaxed acceptance rule (the
  `sly-radiance` profile left `RADIANCE_CACTUS_DELTA` at the image default 0.5 on 2026-10-22; Cactus off only from
  `f8ab79e`, 2026-10-23). Figure 6 now shows the stock-acceptance pair on Sly 1.9.1 (no drafter from campaign
  2026-10-30-1932, window 110,000, against the δ 0 drafter run, window 262,000). The window differs; say if you
  would rather drop the figure to a table.
- OWNER: the 98K row of native Radiance (74.5 / 1,867 tok/s, What to run and Appendix A6) comes from the compare
  batch whose speed tables the KLD report §11 marks "Withdrawn here ... pilot data ... not a published result". The
  article now calls it a pilot in the story and in A6. Keep it as the only depth point of the faithful setup, or drop
  the two speed cells of that row.
- OWNER: why the October 30 runs switched from AMD's Quark MXFP4 build to RedHat's: no source states a reason. The
  article says only that the final form used RedHat's build (the reader's issue 21, last item).
- OWNER: "the one I run now" for Sly 1.14.1 rests on `stack/serve/images.conf` at HEAD (promoted 2026-11-27). Confirm
  that this is the image you run daily.
- OWNER: ledger 4 (the 100K goal of the opening question) is marked as your own goal: no source states it. Confirm.

**Ledger items settled.**

- Ledger 10: the 10K range is now 10,145 to 10,159 (KSPD rows go down to 10,145; DF and the no-drafter run start at
  10,157). Appendix A5 prints 10,157 to 10,158 and 10,157 to 10,159, which match their own rows.
- Ledger 66: the printed host ROCm 10.0.0 holds for both September runs: hipfire (HIP line 10) and stock vLLM 0.29.0
  (V29 line 10, "ROCm 10.0.0 · HIP 7.15.26333"). FAULT line 35 (10.1.0) is the October Sly host, now printed in the
  October 22 setup row. Trace 18 compared the wrong pair.
- Ledger 4: see owner item above.

**Inconsistencies found in version 3 (before this revise).**

1. Figure 6 and the short-version claim "2.8 to 5.6 times" were measured under relaxed acceptance (above), and the
   growing-conversation numbers (185 s against 108 s) too. The story now says so for the conversation and uses the
   stock pair for the claim.
2. Opening and short version credited "card-specific kernels", the heading "8-bit activations". The source (O22A
   finding 1) names one path: MXFP4 weights unpacked in registers, matrix multiplies on the card's fp8 WMMA with fp8
   activations (INFERRED there from Sly's performance notes). Heading, short version and body now name that path, and
   the body says I did not separate format and kernels.
3. "The September build read prompts no faster than llama.cpp" would have been wrong at 8K (1,242 against 890); the
   text keeps "about level past 20K".
4. The decode cause offered under Figure 5 (8-bit KV unpacking) contradicted the July pair, where 8-bit KV left decode
   level; replaced by "I do not know" with that reason.
5. Appendix D printed two addresses that differ in more than bit 44 (the faulting address is another offset of the
   same buffer). Replaced by the report's own pattern: every faulting address `0x6…`, every buffer `0x7…`.
6. "What to run" quoted 98K rates in a row labelled "contexts under 40K", and its llama.cpp rates were the 8-bit KV,
   200K-window configuration that habit 3 advises against. Row relabelled; the text says 16-bit KV at 98K is
   unmeasured.

**Reader issues not applied, or applied in part.**

- Issue 13 (Figure 1 and feed): caption now explains the zigzag; the feed footer now says the July line has no draft
  head. The crossing leader lines in the prefill panel and the feed's label spots and y range are the tool's label
  placement; two spec changes were tried (log y; a 0 to 125 domain) and did not fix them. Tool gap, not a spec gap.
- Issue 15 (a fidelity picture in the story): `figures.py` reads JSONL rows only, and the KL values live in
  pretty-printed `kldf2-*.json` files and an appendix table; the small table stays and the F9 gap stays. The appendix
  chart's caption now explains its extra runs, "heretic" and disagreement against agreement.
- Issue 16 (the hipfire cliff as a picture): no labelled per-depth rows are committed; the table stays (F8 gap).
- Issue 19 (Reproduce): a plain `llama-server` line and project links added; the Sly server stays a wrapper call,
  because no source records a full `docker run` line, and the resolved arguments are in Appendix B. Writing a docker
  command from memory would be an unsourced command.
- Issue 23 (the `<ARTICLE-LINK>` placeholder): by design of the pipeline; replaced at publishing.

**Readability.** `articles.py check`: OK, 0 errors, 0 warnings; story 3,392 words of prose, 3.6 numbers per 100
words, 7 figures embedded, 6 tables.

## Fact-check 2026-12-04 (Haiku `xhigh`, `notes/tmp/2026-12-04-1318-11e98bbe/05-haiku-facts-s4-0.md`, verdict minor)

Applied in the main session: 31 of its 33 sentence fixes (2.7 → 2.6 times decode at 98K; "80 to 100" → "74 to 100";
hedges on the 8-bit kernel mechanism, hipfire's loss, the KLD inference, the one-review forecast and the acceptance
mechanism; "identical requests" → "requests of the same shape"; the method's prefill definition and median exceptions;
the drafter distance 0.064 to 0.066; A5 heading). Ledger rows 79 and 89 corrected, rows 103 and 104 added.

- OWNER: the opening table's third row is now "Same model, same 98K prompt" instead of "Like for like": weights
  (Q4_K_XL GGUF against MXFP4), engine, KV type (q8_0 against fp8) and drafter differ, and the October 22 report calls
  this kind of pair "not like-for-like". The sentence below the table names the differences.
- OWNER: fix 13 not applied (decision 2 keeps the sentence): "It took me a while to see that all of these were one
  problem" holds for the two vLLM gates and hipfire's 32K ceiling only; the source keeps hipfire's cache and the fault
  separate. The heading of that section now says "and other problems".
- Kept "larger and cleaner gain" (owner wording, decision 1); the fact-check found no source for "cleaner".
- Heading of the Sly section now "A card-specific image sped up prompt reading, …" (the 8-bit kernel mechanism is
  INFERRED in O22A, "a direction").
- Not done, ledger hygiene: tags of rows 4, 18, 40, 63, 124 and the settings rows 45, 50, 67, 75, 99 (one `config`
  tag); row 6 "five months" is about four and a half; row 37 fit range is nominal 8K to 100K; rows 24/25 cite
  `gpu_peaks.json`, which lacks the 2,841 MiB cell (HARD line 107 has it); row 54 should also cite
  `docs/findings/vllm/2026-10-22-1643-vllm-mxfp4-atiled-fault-and-llama-swap-serving.md` lines 30, 83, 94; row 33: the
  default-backend 32K run is QUARANTINED (V29 line 48). Config values `0.93` and `1000000` are not ledgered.
- Not done, figures: F1 and F7 label the 98K point "100K" (F5, F6 say 98K); F5/F7 fit ranges printed as nominal sizes;
  the F6 subtitle omits the window difference; the F1 prefill panel's end-label leaders cross (tool label placement,
  needs a `bench/core/figures.py` change).
- Open: probe temperature of the October rows (capture_engine default 0.2 against the server config 1.0); the
  September fixture `bench/workloads/generated/codereview-100000.txt` is not in the tree, so "same request shape"
  rests on token counts (98,104 against 97,952), not a hash.
- Cross-article (03-haiku-consistency): S4.0 says the repository is "not public yet", S5.4 and S6.2 link it without
  that note. Owner decides one wording for all three.

## Figures pass 2026-12-04

- 2026-12-04: F8 (hipfire and llama.cpp prefill against depth, from the hipfire report's §3.1 and §3.2 tables via the new `md_table` source) and F9 (KL distance of 11 runs with 95% intervals, from the `kldf2-*.json` files) drawn and embedded as Figures 8 and 9; the fidelity section's four-row table was replaced by Figure 9 (its agreement values stay in Appendix C), the hipfire table stays because Figure 8 prints no values and draws no fit (a fit over the printed medians gives −0.79 and −1.30, not the report's −0.797 and −1.324 that the table prints). OWNER: the captions now run 1, 3, 2, 8, 4, 5, 6, 7, 9 in reading order; renumbering to reading order means renaming ids and image files, so it was left for your decision.
- 2026-12-04 (publish): reader figure numbers renumbered to reading order in article.md, publish/syndication-devto.md
  and figures.md (old → new: 3→2, 2→3, 8→4, 4→5, 5→6, 6→7, 7→8; 1 and 9 unchanged). File ids in img/ and
  figures.json keep their F-numbers. Appendix C links the campaign chart instead of embedding it (the site build
  could not resolve the `../../../campaigns/…` image path).
