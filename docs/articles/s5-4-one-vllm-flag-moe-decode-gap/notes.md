# Notes: s5-4 "One vLLM flag" (version 3, rewrite and revise 2026-12-03)

Version 3 is a fresh rewrite to the article standard (`.claude/skills/article-write/references/article-standard.md`).
The notes of versions 1 and 2 (gate, eleven owner items, five review passes, condense pass) are in git:
`git show ae2896e:docs/articles/s5-4-one-vllm-flag-moe-decode-gap/notes.md`. What still binds from them is carried
over under "Carried over" below. The revise pass of the same day (after the fact-check and the reader review) is
recorded under "Revise pass" below; the story brief is updated where the revision changed it.

## Story brief

**Reader and decision.** Someone serving a 4-bit (MXFP4) mixture-of-experts model with vLLM on an AMD RDNA4 card, or
deciding whether to. Decision: keep vLLM's default MoE backend or pass `--moe-backend triton_unfused`, and what that
costs.

**The answer in one sentence.** The card was not the bottleneck: vLLM's default backend unpacks all 256 experts of
every layer on every decode step, one flag avoids that and lifts decode from 16.6 to 110.2 tok/s at 10k context, at the
price of slower prompt reading and output that is not verified yet.

**Headline numbers (seven).**

| # | number | where it comes from |
|---|---|---|
| 1 | 16.6 to 110.2 tok/s decode at 10k (6.6 times) | mean of 3 request rows, labels `dflash-k7-10000`, `dflash-unfused-10000`; ratio derived |
| 2 | 15.8 to 67.3 tok/s at 100k (4.2 times) | same files, labels `…-100000`; the gain narrows with depth |
| 3 | about 173 ms to about 27 ms per decode step at 10k | derived: tokens per step (server counters) ÷ decode rate |
| 4 | about 96 GB moved per step, about 150 ms at 640 GB/s | estimate from the model dimensions (research report 16:30, §2); 640 GB/s is a press-listed figure |
| 5 | prefill 14 to 21% slower; whole 256-token request 17.1 s to 4.4 s at 10k but 43.1 s to 34.7 s at 100k | request rows, both files |
| 6 | no-drafter test 6.2 against 8.7 tok/s, with no CUDA graph captured | labels `nospec-10000`, `nospec-unfused-10000`; the wrong turn |
| 7 | 219.8 / 205.0 / 174.5 tok/s for a different 35B stack | Ornith 1.5 on native Radiance, labels `ornith15-w4a8-*`, client-clock rate |

**Arc.**

- *What I expected.* A 35B model with about 3B active parameters per token should be fast on a 32 GB card; goal about
  200 tok/s. The card would be the limit.
- *What happened.* About 16 tok/s, and flat from 10k to 100k. The flat line was the clue: a fixed cost per step.
- *Why.* Reading the backend selection in the image: the two native kernels for 4-bit weights with 4-bit activations
  need other hardware (`gfx950`, CUDA); next in the ranking is `EMULATION`, ahead of every kernel with 16-bit
  activations, and it converts all 256 experts of each of 40 layers to 16-bit on every step. The estimate (about
  150 ms) sits just under the derived step (about 173 ms).
- *The wrong turn.* The first A/B (no drafter) said 6.2 against 8.7 tok/s, far short of the 17 to 25 tok/s that the
  predicted 40 to 60 ms step means at one token per step, and I concluded the backend was not the main cause. Those
  runs had captured no CUDA graph, so the pair does not measure the backend (how much the missing graph cost each
  side is not measured). The A/B with the drafter (graphs captured) gave 16.6 against 110.2. My prediction for that
  setup, 40 to 80 tok/s, was low.
- *The price.* Prefill slower at every depth; deep cold requests with short replies gain little; BF16 activations,
  output unverified; KV pool grows (a gain).
- *The second thing I got wrong.* "No 35B candidate reaches 200 tok/s here" fell the same day to Ornith 1.5 on
  native Radiance. Not an engine comparison.
- *What follows.* Check the boot log; use the flag for replies longer than about 90 tokens after checking output;
  what is still missing.

**Figure plan.**

| figure | question it answers | form | data |
|---|---|---|---|
| Figure 1 (F1, hero) | what does the flag do to decode, and what does it cost in prefill? | `paired_bars`, two panels, request dots | request rows of both vLLM runs |
| Figure 2 (Mermaid) | what does a decode step do in each backend? | flowchart, two paths | code reading (research report §2) for the default path; the flag path inferred from the step time |
| Figure 3 (Mermaid) | why did the first test of the flag mislead? | flowchart, two branches | the two A/B pairs at 10k and whether each captured its graph |
| Figure 4 (F4) | does the step time match the unpacking estimate? | `paired_bars`, one derived panel, reference line | request rows + server counters |
| Figure 5 (F2) | where does a cold request spend its time? | `stacked_split` | request rows |
| Figure 6 (F5) | did anything reach 200 tok/s? | `dot_strip` with a reference line | Ornith request rows |
| Appendix C (F3) | from which reply length does the flag pay off? | `crossing` | request rows |

**Parked in the appendix.** Every request (A); full configuration and commands (B); the cost estimate table and the
break-even curves with their arithmetic (C); the three excluded runs with their numbers, and the community card's
figures (D); glossary.

**Interesting in the sources, not used (the owner can overrule).**

1. The same flag on a second checkpoint: Ornith 1.5 MXFP4 on vLLM with the flag and a 3-token DFlash drafter measured
   95.2 / 71.0 / 66.5 tok/s (findings report, Results). **Used since the revise pass** (orchestrator's decision): one
   sentence with the 10k value in "What to run", the three values in Appendix D, each time saying that there is no
   default-backend run for it and that it does not rank the engines. Still unused: with equal draft acceptance (2.50
   and 2.52 tokens per step) the same base model takes about 11 ms per step on Radiance and about 26 ms on vLLM. That
   is the engine comparison the Do-not-claim list forbids here, and the natural core of a separate article.
2. The research report predicted "about 6 to 8 tok/s" for the default backend without a drafter, and the run gave
   6.2. Left out: that run captured no graph, so the match proves nothing.
3. A native path would touch about 57 of 256 experts per layer for an 8-token step, about 3.9 GB of expert bytes
   against 64.4 GB written by the emulation (research report §6). One line of it is in Appendix C.
4. llama.cpp runs the 35B family at 104 / 71 / 61 tok/s without a drafter (research report §5): the "premise" that a
   35B MoE can be fast on this card. Left out: a different checkpoint (Qwen3.6, GGUF) and it pulls in the 27B
   comparison the skeleton bans.
5. Boot took 168 s with the default backend and 399 s with the flag (recorded command lines). Left out: the times
   include whatever the compile cache did not hold; not a backend cost.
6. The report that carried the wrong verdict had also used 37 ms per step where 27 ms was right (its correction box).
   Left out: a third "I was wrong" in one section is too much.
7. Three-depth log-log fits exist in the findings report (decode exponent −0.186 with the flag). Not printed: three
   depths, iron rule 16.
8. GTT peaks (279 / 180 MiB against 48 MiB for a 27B run with the desktop closed), swap, memory clock, the "368 W
   peak power" line in the research follow-up (odd beside a 210 W cap, not traced).
9. The KV-fit sub-runs of the same campaign (KV group size 1 gave 348,641 tokens on the default backend;
   `docs/guides/vllm/settings.md`).

## Defaults used for open owner decisions

- **Correctness check (skeleton "Before writing", open):** speed-only. Since the revise pass the caveat stands in the
  short version (first screen), in "What to run" (the BF16 paragraph and the first table row) and in the limits, plus
  once in the post; the subtitle keeps only "so far it is a speed result only", and the closing summary no longer
  repeats it. OWNER: if the greedy token-agreement check runs first, replace
  those passages with its result.
- **Data access:** version 2 was prepared for publication with the public repo link
  `https://github.com/dp-craft/r9700` and a canonical article URL; both are kept. OWNER: confirm the repo is public at
  publication, otherwise the Reproduce section must say the data is not public yet.
- **Disclosure:** a `## Disclosure` section at the bottom with the plan §2.8 elements, stating that an LLM agent
  drafted from the owner's reports and the owner edits and owns the text. The byline keeps "independent,
  self-purchased hardware".
- **Post image:** `img/F1-feed-1080x1080.png`.
- **Post link:** the canonical URL of version 2 is kept instead of a placeholder, because version 2 had resolved it.

## Carried over from versions 1 and 2 (still binding)

- **Owner decision 10 (2026-11-24):** the Ornith decode and prefill figures are client-clock rates computed from the
  measured rows, (generated − 1) ÷ (total − TTFT) and prompt ÷ TTFT, not the rows' stored fields (which hold
  Radiance's server timing: 219.9 / 205.4 / 175.2 tok/s). The article says "computed on the client clock" in plain
  words (Figure 6 footer, How I measured, Appendix A); the ledger tags them INFERRED. The findings report tags them
  MEASURED; a later errata pass must not "fix" the article back.
- **Owner decision 11 (2026-11-24):** about 200 tok/s is the owner's goal and stopping point, not a limit of the card.
  The article says "It was a goal, not a limit of the card."
- **100k default-backend decode:** 15.8 (mean of 3); 14.22 appears only as one request in Appendix A, never as the
  statistic.
- **100k ratio:** 4.2 times (67.273 ÷ 15.840 = 4.247). The findings report prints "4.3x" (double rounding). OWNER:
  dated NOTE in the findings report.
- **Neither run set `HIP_FORCE_DEV_KERNARG` or `HSA_OVERRIDE_GFX_VERSION`** (recorded command lines, read again
  2026-12-03 with `git show 19fa7c6:bench/runs/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-unfused/cmdline.txt`).

## OWNER items

1. OWNER: the correctness check (above). It is the one thing between this article and a recommendation without
   "review".
2. OWNER: the article now prints the three excluded runs' decode rates (6.2, 8.7 and 16.8 tok/s at 10k) as the story
   of the wrong turn and in Appendix D, each time saying they do not measure the backend. Versions 1 and 2 printed
   none of them. The Do-not-claim item ("that the no-drafter or MTP arms measure backend cost") is obeyed as worded,
   but say so if you want the numbers out again.
3. OWNER: the capture-size guess for the missing CUDA graphs (capture sizes start at 8 tokens; a plain step has 1, a
   4-token MTP step 5) is printed as "my best guess, not tested". It is the writer's inference from the recorded
   command line; the source reports call the cause open. One boot with a capture size of 1 would settle it.
4. OWNER: 640 GB/s rests on press listings (Tom's Hardware, HotHardware); AMD's own page timed out when the research
   report was written. Replace with the vendor page if it can be fetched (iron rule 3).
5. OWNER: the operating system on the run date is not recorded in any source. Version 2 printed "Ubuntu 24.04"; the
   box reports Ubuntu 26.04.1 LTS today (`/etc/os-release`, 2026-12-03). Version 3 prints the kernel only
   (7.0.0-38, from the findings report header). Add the release if you know what ran on 2026-11-04.
6. OWNER: "the dense 27B model I normally serve" and "roughly twice what the dense 27B gives me" print no 27B rate
   (open conflict across three reports). Drop both if the rule means no 27B mention at all.
7. OWNER: `publish/` (five channel derivatives of version 2) is stale against version 3. Not touched here; the
   publish step regenerates it.
8. OWNER (tool question, not changed here): the figure tool appends `(INFERRED)` or `(CLAIMED)` to every derived
   annotation and reference label and adds the key "dashed or hollow marks = INFERRED" to the footer. The standard
   asks for no upper-case tags in the story; the figures still carry them by the tool's convention (the owner
   declined to drop them on 2026-11-24). "my 200 tok/s target (CLAIMED)" reads oddly. Decide whether the tool should
   offer plain words ("derived", "my target").
9. OWNER: the feed image is about 40% empty below the bars (known since 2026-11-24, a tool layout matter).
10. OWNER: the reader review asks why the output check was not simply rerun with a larger token budget (its issue 6:
    the cut-off smoke test "reads as a skipped five-minute check"). No source gives a reason, so the article states
    only what was run and that the greedy comparison "is not done". The real fix is owner item 1: run it, then the
    short version, the BF16 paragraph, the first table row and the first limit can be replaced by its result.
11. OWNER: the opening now says the 35B was "several times slower than the 27B" with no figure, because the skeleton
    bars a 27B reference number (three reports disagree: 86.9, 100.2 and 122.3 tok/s at 10k). The reader review asked
    for the number on the first screen (its issue 7). Against every one of the three figures the wording holds (5 to 7
    times). Release one 27B figure with its conditions if you want it printed.
12. OWNER: "Sly for short" is how the article names the image `ghcr.io/slybase/vllm-sly-radiance`, so that the figure
    footers ("vLLM 0.32.0 (Sly 1.9.1)") and the post have a referent. If the project has an official short name,
    replace it in the story, the setup table, the glossary and the post.
13. OWNER: "How I measured" now has one sentence that explains the figure tool's `INFERRED` and `CLAIMED` marks to the
    reader, because the tags stay on the figures (item 8). Remove it if the tool gets plain words.

## Could not verify

- **What `triton_unfused` does inside.** The sources establish what the default backend does (file and line numbers
  in the research report §2) and that `triton_unfused` passes the device gate, accepts SiLU and takes the MXFP4
  weights (§3). None describes its kernels. Version 2 said "by code inspection, it dequantizes only routed experts";
  no source says that. The rewrite pass said the kernels run "on the 4-bit weights" and called that "my reading of
  the code and the boot log"; the fact-check showed that neither source says it. Since the revise pass the node says
  only "no full unpack", and the caption gives the evidence: a derived step of about 27 ms is too short to write
  64.4 GB of copies at the listed 640 GB/s (about 100 ms). That is an inference from two estimates, not a profile.
- **Whether `triton_unfused` sits in the ROCm priority list at all, behind `EMULATION`, or is only reachable by the
  flag.** The research report §2 says `EMULATION` is placed before every backend with BF16 activations; the findings
  report (consequence 9) says vLLM's MTP comment about `TRITON_UNFUSED` sits on the non-ROCm selection lists. The
  article says vLLM "ranks behind `EMULATION`" the kernels with 16-bit activations and that this one "is never chosen
  by default", which holds either way.
- **The BF16 risk paragraph** ("on paper the more precise of the two, so I do not expect garbage"; "its answers can
  differ from the default backend's"). The facts under it are sourced (the scheme is 4-bit weights with 4-bit
  activations, the default backend fake-quantises the activations, the flag's log line says BF16 activations, quality
  effect unmeasured). The judgement is the writer's inference, written in the owner's voice. OWNER: strike "so I do
  not expect garbage" if you would not sign it.
- **Upstream vLLM.** Everything was read and run in the Sly image. Whether plain upstream vLLM on `gfx1201` selects
  the same way is not checked; the limits say so.
- **Why prefill is slower with the flag, why the KV pool grows, why no graph was captured without a drafter:** open
  in every source; the article says so.
- **"About 3B active per token"** rests on the model name (A3B) and the profile header "256 experts x top-8"; no model
  card was fetched in this pass.
- **The share of the step spent unpacking** is arithmetic, not a profile (research report §10).
- **Order of events on 2026-11-04.** The sources give: diagnosis and prediction (16:30), the wrong interim conclusion
  from the no-drafter rows, the drafter A/B overturning it, the "no candidate" verdict (17:02), the Ornith run and the
  correction (17:46). Whether the missing-graph line was noticed before or after the drafter A/B is not recorded, so
  the text and Figure 3 do not claim an order for that step.

## Inconsistencies found in version 2 (against its sources or within itself)

1. **"Ubuntu 24.04"** in the setup table: no source; the box runs 26.04.1 today (OWNER item 5). Removed.
2. **"By code inspection, it dequantizes only routed experts"**: no source (see above). Reworded and hedged.
3. **"~143k extra tokens into ~1.5 GiB"** (KV section, ledger V2): the 1.5 GiB footprint has no source; the ledger row
   itself calls it an estimate "from Qwen3.5 full-attention layers". Removed.
4. **"Tight per-request values rule out noise"** for the prefill drop, next to "why 50k fell sharpest is unprofiled,
   though extra unfused kernel launches are one candidate": the candidate has no source. Removed; the article says
   "I have not profiled why".
5. **"likely from temperature 1.0 sampling variance"** for the request spread: no source isolates the cause. Version 3
   reports the spread and gives no cause.
6. **"near `triton_unfused`'s ~27 ms step"** as support for a ~23 ms residual: arithmetic on two estimates presented as
   corroboration. Removed.
7. **Recommendation 2 of version 2** ("without DFlash, include 1 in `cudagraph_capture_sizes`") stated the untested
   capture-size guess as an instruction. Version 3 says "my best guess, not tested".
8. **"113 MiB free at peak before Chrome/GNOME Shell crashed"**: the crash came about 7 minutes after the probe ended,
   with the server idle (findings report, consequence 6). Version 3 says "a few minutes after the run".
9. **The opening table (9 columns)** repeated the model id in six rows and mixed measured and derived columns. It is
   gone; Appendix A holds every request.
10. **Voice:** "we/our" throughout; version 3 is first person singular.
11. No **number** of version 2 was found wrong against the committed rows: all 18 vLLM request rows, the 9 Ornith
    rows, the counters and every mean and ratio were recomputed on 2026-12-03 and match.

## Do-not-claim, checked item by item (version 3, after the revise pass)

| item | status |
|---|---|
| `triton_unfused` output is correct | not claimed; "not verified" in the short version, "What to run" (BF16 paragraph, first table row), the limits and the post; the subtitle says "a speed result only" |
| recommended by AMD or vLLM | stated as not; the community card is named as such |
| MTP on it | "not tried" on this model; vLLM's own code comment quoted as a warning with "no symptom documented"; the failed load on another checkpoint (one boot with the flag, two with other backends) |
| anything past 100k or a fitted exponent | none; the limits say three depths, no curve |
| Radiance beats Sly/vLLM on the same model | denied in words in the Ornith section and the Figure 6 footer; the new sentence on Ornith MXFP4 with the flag (95.2 tok/s) says it "does not rank the two engines either" |
| no-drafter or MTP arms measure backend cost | stated as not, wherever their numbers appear (OWNER item 2); the rewrite's sentence that both servers "were spending their time on launch overhead" is removed (fact-check issue 2) |
| the ROCM_ATTN 2.8 tok/s row | absent |
| "35B vs 27B 2x" as a headline | absent; three 27B mentions without a rate: the opening twice ("should outrun", "several times slower") and the goal sentence (OWNER items 6 and 11) |
| coding quality of any arm | stated untested |

## Revise pass, 2026-12-03

Inputs: the fact-check (`VERDICT: major`, 3 must-fix, 12 should-fix, 5 `MISSING`) and the reader review
(`VERDICT: minor`, 19 issues, a cut list). Nothing is disputed: every fact-check issue was confirmed against the
cited source and applied.

**What the rewrite pass got wrong (found by the fact-check, confirmed here).**

1. "14 to 22% slower": a double rounding. The 50k change is −21.496%, which is 21 as an integer. Now "14 to 21%"
   (story twice, ledger row 6). Figure 1 keeps −21.5% (one decimal).
2. "Both were spending their time on launch overhead, and the backend difference was buried under it": no source
   measures or attributes launch overhead for the runs without a captured graph. Removed; the text now says that every
   step launched its kernels one at a time, that the cost per backend is not measured, and that the pair does not
   measure the backend. Version 2 carried the same claim.
3. "Each one checks the GPU first, and they are gated on other hardware": contradicted by the article's own next
   section (`triton_unfused` passes the gate). The mechanism is the ranking: `EMULATION` comes before every kernel
   with 16-bit activations. Rewritten from the research report §2.
4. Figure 2 said the flag path runs "on the 4-bit weights" and called it a reading of the code and the boot log.
   Neither source says that (see "Could not verify").
5. The prediction "40 to 80 tok/s" (made for the drafter's 2.9 tokens per step) was set against the no-drafter test.
   The story now sets the step-time prediction (40 to 60 ms, 17 to 25 tok/s at one token per step) against that test
   and quotes 40 to 80 tok/s beside the drafter test.
6. "On another checkpoint the two would not load together in three boots": only one of the three boots used the flag.
7. "My own launcher still boots the default": the profile does, but the start script adds the flag.
8. Post: "did not change with context depth at all" (the rows give 16.6 / 15.4 / 15.8); now "barely changed".
9. "Lossless acceptance" had no visible source; now "stock acceptance (`RADIANCE_CACTUS_DELTA=0`)".
10. The smoke test ran on both flag runs, not one. The prompt-token ranges in the method are those of the vLLM runs
    only (the Ornith 50k row has 49,328).
11. The "5.4 tokens per step" argument was attributed to the original verdict; that report used 37 ms per step and
    was corrected to 27 ms later. The text now says "in the form I corrected later".
12. Mermaid node labels longer than five words; all are five or fewer now.

**Fact-check `MISSING:` items.** Worked in: vLLM's code comment `TRITON_UNFUSED has bug with MTP support` (limits and
Appendix D) and the flag on a second checkpoint (95.2 tok/s at 10k in "What to run", three depths in Appendix D).
Parked here, not in the article:

- A wrong int4 checkpoint has the same trap: a W4A16 GPTQ checkpoint with act-order, or an AutoAWQ layout, is rejected
  by the Triton int4 backend and falls to int4 `EMULATION` without a word (research report 16:30, §4, read from the
  image). Worth a sentence in a follow-up on checkpoint formats.
- Boot time: 168 s on the default backend against 399 s with the flag (recorded command lines; findings report,
  boot column). Not a backend cost: compile-cache state is not separated.
- A failed load (the built-in draft head with the flag) leaves the container up, so the launcher waits until its
  timeout (`docs/guides/vllm/known-issues.md`, MTP entry).

**Reader review: what was applied.** Italic question lines cut from five to two ("Was the drafter just luckier in the
second run?", "So is the flag free?"); the output caveat reduced to the short version, "What to run" and the limits;
BF16 activations explained in "What to run" and the glossary; Sly, the drafter and Radiance introduced at first use;
Figure 2 without the two eights; Figure 3 redrawn; the KV pool and the Radiance headroom note moved to the bottom
sections; the decision table in plain sentences (the "production traffic" row is gone, the first row carries it); the
second scattered group replaced by "the spread shows it" with the one named example; the closing summary no longer
says "as predicted"; the post names the fallen verdict concretely.

**Reader review: not applied, or applied differently, and why.**

- *Issue 1 (upper-case tags on every figure).* The tags are printed by `bench/core/figures.py`; the orchestrator
  ruled them a tool convention and an open owner question (OWNER item 8). Not changed. My own figure texts carry no
  tag; the one label I could reword is "my 200 tok/s goal" (was "target"), and "How I measured" explains the marks.
- *Issue 2 (hollow Ornith dots, solid vLLM dots).* Not unified: the vLLM rows store the client-clock rate, the
  Radiance rows store the engine's server timing, and owner decision 10 fixes the client-clock rate for Ornith. The
  Figure 6 caption now says why the dots are hollow.
- *Issue 4 (say the missing graph capped the flag side and the default side was already at its floor).* Not printed.
  It is arithmetic on the excluded rows (6.2 tok/s is about 161 ms per step, 8.7 is about 115 ms) used as a backend
  measurement, which the Do-not-claim list forbids, and the fact-check asked for the opposite direction (no
  attribution at all). The seam is closed by removing the overstated sentence.
- *Issue 6 (why not rerun the check).* No sourced reason exists; see OWNER item 10.
- *Issue 7 (the 27B's rate in the opening).* In words only; see OWNER item 11.
- *Issue 9 (Figure 3: move to the top or cut).* Neither: redrawn as a two-branch diagram of the two tests, kept in
  its section. A roadmap at the top would need the 200 tok/s goal and the Ornith result on the first screen, before
  the story has set them up.
- *Issue 12 (post: "a different stack did 219.8 that afternoon").* The post now states the fallen verdict concretely
  but without the two extra numbers: the agent rule for the post is at most two numbers, each with one meaning.
- *Subtitle.* The reader review counted five statements of the output caveat in the article; the subtitle was one.
  It is shortened to "so far it is a speed result only" rather than dropped, so the title is never read without its
  limit.

## Readability warnings kept

None: `python3 docs/articles.py check` and `check --publish` both print `OK: 0 errors, 0 warnings` (2026-12-03, after
the revise pass). The check counts 2,510 words of story prose; that count includes the alt texts of the five embedded
images (about 300 words), so the prose a reader sees is inside the standard's 2,500.

## Tool observations (nothing changed in any tool)

- `docs/articles.py` readability: the list-marker pattern is applied with an unanchored `sub`, so the first
  "digits, full stop, space" inside a paragraph (a sentence ending in a number such as "2.95. So") is removed as if
  it were a list marker. Two sentences then merge (it reported a 46-word sentence that does not exist) and one number
  drops out of the density count. Suggested fix: anchor the substitution at the start of the unit. The sentence in
  question now ends "2.95 of them."
- `bench/core/figures.py`: provenance words in upper case on every derived annotation and reference label (OWNER
  item 8); the 1:1 feed image leaves about 40% of the canvas empty (OWNER item 9); in the break-even figure the 50k
  annotation touches the grey estimate line (passes the layout check, still readable).

## Cut candidates

- From the reader review's cut list, not applied: the image environment variable list in Appendix B (about 90
  words). It is reproducibility detail in a bottom section and does not break the flow; it could become a link to
  the profile file once the repository is public.
- The sentence on the second checkpoint in "What to run" (the three values stay in Appendix D) if the story should
  lose 60 words.
- Figure 3 if the owner finds two Mermaid diagrams one too many; the section then needs the small table of
  Appendix D moved up as its visual.
- Done in the revise pass: the side note on Radiance's headroom moved to Appendix D; the KV pool moved to "How I
  measured".
- Appendix C's break-even figure could return to the story if short-reply workloads matter to the audience.
- The sentence on the three failed MTP boots in "What I did not measure".

## Resolved 2026-12-03 (main session)

- OWNER items 8 and 13: the owner left the figure tags to the main session. `figures.py` now prints plain words
  on everything a reader sees (`derived`, `claimed`, `measured`); the strict tags stay in `img/values.md`,
  `img/sources.json` and the spec keys. All figures re-rendered; the sentence in "How I measured" that explained the
  upper-case marks was rewritten.
