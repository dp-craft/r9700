# Notes — s5-4 "One vLLM flag" (draft 2026-11-24, revised 2026-11-24, pass 2)

## Gate

Not blocked. Tier A; every Key number the thesis needs is `quotable`; the two `fix first`-style items in the
skeleton's "Before writing" list are done (errata pass 2026-11-23: 1630 meta and SUPERSEDED marker, 1702 NOTE on
15.8 vs 14.22, 1535 §2 SUPERSEDED note). The open item, owner decision 2 (correctness check first, or speed-only),
is a publishing decision per plan §7 ("not a visual dependency"), so the draft takes the speed-only branch.

## Defaults used for open owner decisions

- **Data access while the repo is private:** private variant of plan §2.4. The article prints the stack line,
  launcher and probe commands, row labels, campaign stamp and every request's values (Appendix A), and says the data
  is not public yet. No "every number links to its row".
- **Drafting workflow and disclosure:** a disclosure block under the stack line with the §2.8 elements; hardware
  source and editor are `[OWNER: …]` placeholders; it states that an LLM agent drafted from the owner's reports.
- **`MEASURED` declared once per section (§2.4):** used in Results ("All figures in this section are `MEASURED` …
  unless tagged") and in the key-table lead-in. Pending owner approval (exception to iron rule 1 for articles).
- **G10:** not needed for this post; its image is a chart (F1p), which is blocked on G4 and G1 instead.
- **Owner decision 2 (correctness check):** speed-only. "Correctness not yet checked" is in the subtitle (first
  screen), the summary and the post's caveat. OWNER: if the check runs first, replace the Limits paragraph, the
  subtitle and the post caveat with its result.

## OWNER items

1. OWNER: byline name; hardware source and any affiliation (disclosure (a)); who edited (disclosure (b)).
2. OWNER: decide decision 2 (run the greedy token-agreement / few-TS-tasks check, or publish speed-only as drafted).
3. CLOSED (revise 2026-11-24): `HIP_FORCE_DEV_KERNARG` was not set in either run. Read in the recorded command lines,
   `git show 19fa7c6:bench/runs/2026-11-04-1557-35b-perf-10k-50k-100k/{dflash-k7,dflash-unfused}/cmdline.txt`. The
   profile gained `HIP_FORCE_DEV_KERNARG=0` on 2026-11-17 (commit f8c471e). The stack line now says `MEASURED`.
4. CLOSED (revise 2026-11-24): every engine flag, drafter setting, Sly variable, template mount and sampling default
   in Appendix B was checked token by token against the same recorded command lines; Appendix B now lists them from
   there (not from the profile as committed today). The two lines differ only in the trailing
   `--moe-backend triton_unfused`. The chat template is the snapshot's own `chat_template.jinja`, mounted as
   `/templates/chat_template.jinja`. The same files give `up_after_s` 168 (`EMULATION`) and 399, and the full
   model and drafter revisions.
5. OWNER: host OS and ROCm in the stack line (Ubuntu 24.04, ROCm 10.1) come from CLAUDE.md's fixpoints, not from the
   1746 header (which records kernel 7.0.0-38 but no host ROCm). The image is `rocm10.1`. Confirm the host ROCm on
   2026-11-04.
6. CLOSED (revise 2026-11-24): neither recorded command line sets `HSA_OVERRIDE_GFX_VERSION`; Appendix B says so.
7. OWNER: 640 GB/s is `CLAIMED` from press listings (Tom's Hardware, HotHardware; 1630 says AMD's own page timed
   out). Iron rule 3 prefers Tier-1; replace with AMD's spec page if it can be fetched.
8. OWNER: links to fill: `[METHOD-ARTICLE-LINK]` (the setup-and-method piece), the next article (the bit-44 fault),
   `<ARTICLE-LINK>` in the post.
9. OWNER (hypothesis; since the revise pass one sentence of it is in Method, tagged `INFERRED`, "untested", with
   "why no graph was captured is open", because the reader review asked why the discarded runs were discarded): the engine layer captures full-decode graphs only for sizes
   `[8,16,…,64]`; a no-drafter decode step has 1 token, a DFlash K=7 verify step 8. That may be why the no-drafter
   arms logged `Capturing CUDA graphs (FULL): 0it` while the DFlash arms captured graphs (the MTP K=4 arm, 5 tokens,
   would also fall below 8). `INFERRED` by the writer from `sly-official/_engine.env`; the source docs call the cause
   OPEN. Worth one boot with a capture size of 1 before any article states it.

## Could not verify / discrepancies found

- **Ornith decode and prefill statistic (1746).** The committed rows' `decode_tok_s` field for the Radiance arm is the
  engine's own server timing; its means are 219.93 / 205.40 / 175.17. 1746 prints 219.8 / 205.0 / 174.5, which the
  rows reproduce exactly as the mean of the client-clock rate (gen_tokens − 1) / (total_s − ttft_s): 219.76 / 204.96
  / 174.54, the definition the vLLM rows use. Prefill: 1746's 13,059 / 8,029 / 5,301 match the mean of per-request
  prompt ÷ TTFT (13,059.4 / 8,029.3 / 5,300.7). (Revise: the draft computed mean prompt ÷ mean TTFT, got 8,027.1 and
  suggested a NOTE in 1746; that suggestion is withdrawn, 1746 is right.) Appendix B now names the server-timing
  field and says it is not quoted. F5 in figures.md carries the trap.
- **Skeleton cites `0912` "A3" for the fp8 KV null.** The numbers (65,381 / 138,416) are in §Finding A2; A3 is the MTP
  tax. Source wins: the ledger cites A2.
- **Skeleton outline 4 lists the KV change under "what the flag costs".** 305,666 → 448,702 tokens is a gain; the
  article reports it as a side effect in the favourable direction, with "we did not trace why".
- **Settings.md "prefill −14–21%" vs computed −13.8 / −21.5 / −13.7%.** Followed plan §4: per-depth values, range
  printed as 13.7–21.5%, never "14–21%".
- **"Chrome and PyCharm were open during these two runs."** 1746 says "the Radiance and Qwen 35B arms ran with them
  open"; read as both Qwen 35B arms. Confirm.
- **The KV pool growth with `triton_unfused`** has no explanation in any source; the article says so.
- **"~3B active"** rests on the model's name and CLAUDE.md's note for the A3B family; no card fetch in this pass.
- **The skeleton's ~115-line size** is a floor; the draft is long by request (body ~4,700 words).
- **Plan §2.3 hedge lexicon:** no fixed lexicon exists yet; the draft hedges with numbers and tags only.
- **Series card vs post number budget.** The S5 series card wants every post to repeat image tag with digest, vLLM
  version, checkpoint, drafter and K, MoE and attention backend, Cactus δ, fp8 KV, `--max-model-len`, gpu-mem-util,
  power cap, kernel, kernarg state, template and statistic; plan §2.2 allows at most two numbers. The post carries a
  one-line setup (image tag, vLLM version, checkpoint, drafter, power cap, statistic) and leaves the rest to the
  article. OWNER: confirm or ask for the full line.
- **Post length** 1,378 characters (body), against the skeleton's ~1,500.

## Do-not-claim, checked item by item

| item | status in the draft |
|---|---|
| `triton_unfused` output is correct | not claimed; "not yet checked" in subtitle, summary, Limits, post |
| recommended by AMD or vLLM | stated as not; community card `CLAIMED` |
| MTP on it | only the load failure (Ornith MXFP4) and "not tried" (Qwen) |
| anything past 100k or a fitted exponent | none; "no exponent is printed and nothing is projected past 100k" |
| Radiance beats Sly on the same model | explicitly denied in the verdict section and the F5 caption |
| no-drafter or MTP arms measure backend cost | stated as not; no numbers from them printed |
| the ROCM_ATTN 2.8 tok/s row | absent |
| "35B vs 27B 2x" | no 35B-vs-27B claim. Revise added two 27B mentions without a rate: the ~200 tok/s target is "roughly twice the decode of the dense 27B" (the owner's goal, 1630 §1; the 27B rate is not printed, with the open conflict named), and a GTT peak of 48 MiB from the 27B run (memory, not speed; fact-check issue 7). OWNER: drop either if the rule means "no 27B at all" |
| coding quality of any arm | stated untested |

## Revise pass 2026-11-24 — review issues

**Fact-check (49), all 15 applied.** 1 verdict step time 37 → 27 ms and "The conclusion for Qwen on Sly held"; 2
"consistent with the mechanism … size prediction was too low"; 3 MTP bullet split from the source comment; 4 lossless
acceptance wording; 5 kernarg `MEASURED` + Appendix B date wording, OWNER 3/4/6 closed; 6 `EMULATION` boot 168 s with
the compile-cache caveat (kept the column); 7 "ran out of VRAM: at least 1,027 MiB stayed free" and the GTT sentence
with 48 MiB (verified in `results/gpu_peaks.json`, run `2026-11-04-1740-27b-sly-baseline/sly-27b-dflash`); 8 the
14.22 median removed from the Appendix A note; 9 Ornith client-clock definition plus the server-field sentence; 10
inline tags (15 s / 2.3 s `MEASURED`, `CLAIMED` model facts and MX block, `INFERRED` on 13.7–21.5% and +47%); 11 totals
at 0.1 s; 12 tokens per step includes the sanity prompt; 13 cached-token wording; 14 post "avoids that path; per-step
time fell about sixfold" plus "mechanism from reading the code"; 15 ledger #65 corrected, the 1746 NOTE suggestion
withdrawn. Should-fixes not applied: none.

**Reader review (50), applied.** Drafter, concurrency 1 and MXFP4 scope in headline/subtitle/summary/Who/Limits/
Recommendation (1–3); which setups land on `EMULATION` (3); Sly vs native Radiance defined, selector read in the
image's vLLM 0.32.0 and not diffed against upstream (4); transient per-layer copy and "8 tokens checked per step
(1 + 7 drafted)" (5); the ~23 ms subtraction, tagged as arithmetic on estimates (6); break-even subsection and F3
(7); acceptance not recorded per request, drift not ruled out (8); why missing graphs matter, cause open (9);
50k prefill penalty unexplained plus one `INFERRED` hypothesis for the prefill cost (10); KV growth hypothesis
`INFERRED`, untested (11); verdict section moved after "Why it happens", shrunk in summary and post (12); target
motivated without a 27B number (13); 210 W explained (14); kernarg clause (15); meta sentences removed (16; also on
the cut list, removed because the review raised them as a clarity issue); post voice made "I" throughout (20); post
setup line (21); 14.5 vs 14.4 stated as rounding (22).
**Reader review, not applied:** 17 repetition (left for condense); 18 F3 reconsidered: kept as F5, beside the moved
verdict, because the reader's own KEEP list keeps "What this does not show" and the figure carries it; 19 OWNER
placeholders stay as asked.

**Figures walk (no-quota rule).** Added F3 (break-even crossing, a pattern the reader must see) and F4 (step time per
depth: flat vs growing, the pattern behind both "fixed per-pass cost" and "the gain narrows"). Considered and not
added: a per-request spread figure (F1 already draws each request as a dot), a KV/VRAM figure (two values per
backend; stays a table), a traffic-breakdown chart (estimates; stays a table, its floor appears as a tick on F4).

## Revise pass 2 (2026-11-24) — fact-check recheck (53) and free-check failures

**Fact-check recheck (53), all five should-fixes applied; nothing disputed.**
1. Boot caveat: "whose cache state differed" was unsourced (both recorded command lines mount the same persistent
   caches). Now: "includes any kernel compilation that the persistent compile cache did not already hold, which was
   not recorded per boot". Ledger #60 caveat changed to match.
2. GTT comparison: the 27B run (48 MiB) ran with Chrome and PyCharm closed (1746 §Methodology & caveats). Both places
   (memory paragraph, "A shared desktop" limit) now say so and name the open desktop as one candidate, untraced.
3. Break-even: under the article's decode definition the first token arrives with the TTFT, so the crossing is
   1 + ΔTTFT ÷ saving = 6.56 / 53.47 / 88.39. Printed "about 7, 53 and 88" in the heading, body, F3 caption/alt,
   "Where the flag loses" and the Recommendation; F3 lines redefined as TTFT + (n − 1) ÷ decode over 1–256.
   "About 90" in the Recommendation stands. Ledger R3, figures.md F3 updated.
4. Step-time ratio: the post's "about sixfold" had no depth and was not in the article. Article step-time paragraph
   now carries "(about 6.5× shorter, `INFERRED`)" at 10k; the post says "at 10k context ... about 6.5-fold".
   Ledger R20, P5.
5. Appendix B: added the recorded `--skip-mm-profiling`, `--enable-mm-embeds`, `--limit-mm-per-prompt.image 0`,
   `--limit-mm-per-prompt.video 0`, `--enable-auto-tool-choice`, `--enable-force-include-usage`,
   `--enable-prompt-tokens-details`, `--shm-size 16g`, the three persistent cache mounts and
   `TORCHINDUCTOR_CACHE_DIR`, plus a line that host plumbing (device nodes, group ids, security options, host paths)
   is omitted. Reproduce now says "apart from host-specific container plumbing". OWNER 4's "every engine flag" now
   holds in both directions. The gloss on `--skip-mm-profiling` is hedged "by its name": no repo source describes
   what the flag does (only argv listings); OWNER: confirm against vLLM 0.32.0's help text or drop the gloss.
- Ledger only: P4 now cites plan rule C13 (feed size), not C12.

**Free-check failures, applied.** The five figure-spec titles no longer end with "— see figures.md". The post's
"I print" and "my own earlier verdict" are now "We print" and "our own earlier verdict" (the reader review of pass 1,
item 20, had asked for "I" throughout; the orchestrator's voice rule, matching the article's "we", wins).
Also, by the same rule, the article's disclosure block no longer says "my benchmark reports ... are mine"; it says
"the author's", so the article never mixes "I" and "we". OWNER: if the disclosure should be in the owner's first
person, the body's "we" has to be reconsidered with it.

## Cut candidates (for the condense pass; not applied)

- Appendix D (terms) repeats definitions already given inline; keep only if the reader review asks for it.
- Appendix C (external figures) is context only; could shrink to the Capicua25x line, the one that corroborates the
  emulation result.
- The "13.7–21.5%" range is printed in the summary, Results, "Where the flag loses", and Recommendation; one or two
  of those can go.
- The step-time column in the key table duplicates the Results paragraph and the "Why" section.
- "Other defaults that cost us": the fp8 KV row is a different model and image; it could move to an appendix or a
  later piece, keeping only the headroom row (which connects to the verdict run).
- Method's "What was discarded" paragraph could move to an appendix, leaving one sentence in Method.
- "Why it matters" second paragraph (MoE and MXFP4 basics) overlaps Appendix D.
- Appendix B engine-flag list is long (longer since pass 2 added the remaining recorded flags); the launcher env
  block may be enough for most readers, with the full list kept for the repository.

### From the reader review (50), copied, not applied (line numbers refer to the first draft)

- article.md:282–303, "Other defaults that cost us, and one setting that bought nothing". Different model (27B),
  different engine (native Radiance), different date (September). Keep one sentence in the Recommendation (headroom)
  if native Radiance stays. About 480 words.
- article.md:187–218, verdict section plus its figure (now F5). Condense to a ~100-word aside: the earlier verdict,
  the measurement that overturned it, why it is not a comparison, the correction made. Move the timestamps and the
  search-miss detail to an appendix or the corrections log. About 350 words.
- article.md:437–447, Appendix B Ornith run command. Only needed if the verdict section keeps its measurement detail.
  About 80 words.
- article.md:103–106, the step-time and tokens-per-step derivation; could move to Appendix A next to the counters.
  About 70 words.
- article.md:359–362, Corrections; a single "None yet" line is enough. About 40 words.
- article.md:53–54 and 183–185, meta sentences (already removed in the revise pass as a clarity issue).
- article.md:449–459, Appendix C third bullet (issue and PR numbers); say what they report or drop them (revise added
  a one-line description). About 30 words.
- article.md:274–277, the MTP bullet; could shrink to one line plus the source comment. About 50 words.
