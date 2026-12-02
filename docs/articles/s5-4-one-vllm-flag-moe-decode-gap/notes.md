# Notes — s5-4 "One vLLM flag" (draft 2026-11-24, revised 2026-11-24, pass 2; owner decisions 10–11 applied 2026-11-24; figure-review pass 2026-11-24; tool-fix pass 2026-11-24; condensed 2026-12-01; v2 human-first rewrite 2026-12-02)

## Gate

Not blocked. Tier A; every Key number the thesis needs is `quotable`; the two `fix first`-style items in the
skeleton's "Before writing" list are done (errata pass 2026-11-23: 1630 meta and SUPERSEDED marker, 1702 NOTE on
15.8 vs 14.22, 1535 §2 SUPERSEDED note). The open item, owner decision 2 (correctness check first, or speed-only),
is a publishing decision per plan §7 ("not a visual dependency"), so the draft takes the speed-only branch.

## Defaults used for open owner decisions

- **Data access while the repo is private:** private variant of plan §2.4. The article prints the stack line,
  launcher and probe commands, row labels, campaign stamp and every request's values (Appendix A), and says the data
  is not public yet. No "every number links to its row".
- **Drafting workflow and disclosure:** originally drafted with owner-identity placeholders in the screen-1 disclosure block; resolved in final publication prep (`Peter Dajka / dp-craft`, self-purchased hardware, zero affiliation, public `https://github.com/dp-craft/r9700`) and moved to `## Methodology, Hardware & Disclosures` in v2.
- **`MEASURED` declared once per section (§2.4):** used in Results ("All figures in this section are `MEASURED` …
  unless tagged") and in the key-table lead-in. Pending owner approval (exception to iron rule 1 for articles).
- **G10:** not needed for this post; its image is a chart (F1p). Since the figures.json pass (2026-11-24) F1p is the
  `feed` variant of F1 in `figures.json`, rendered 2026-11-24 as `img/F1-feed-1080x1080.png` (`ready`).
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
10. DECIDED (owner, 2026-11-24): "legyen őszinte amit generálunk" (what we generate must be honest), option (a).
   The figure tool's `INFERRED` tag on F5's 219.8 / 205.0 / 174.5 stays; the article now says the same thing the
   figure says: client-clock rates computed from the measured rows, (gen_tokens − 1) ÷ (total_s − ttft_s), not a field
   the probe stored (the stored fields hold Radiance's server timing). Applied in the correction section's Ornith
   paragraph, the F5 caption, Appendix B's Radiance paragraph and ledger #64. No tool change, no number change.
   Writer's extension, for the owner to confirm: the Ornith prefill 13,059 / 8,029 / 5,301 (ledger #65) is computed
   the same way (prompt ÷ TTFT per request) and printed in the same sentence, so it got the same `INFERRED` tag and
   description; otherwise one sentence would carry two tags for two numbers of one kind. OWNER: revert #65 to
   `MEASURED` if the decision was meant for F5's decode only. The vLLM rows' `decode_tok_s` / `prefill_tok_s` are
   stored fields and stay `MEASURED`.
11. DECIDED (owner, 2026-11-24): "a claimed nem jelenti, hogy nem lehet tovább optimalizálni, tehát ott szándékosan
   megálltunk" (CLAIMED does not mean it cannot be optimised further; we deliberately stopped there). The 200 line
   stays `CLAIMED` as the owner's target, relabelled "~200 tok/s target" in `figures.json` (was "~200 tok/s target,
   called out of reach"); the F5 alt now ends "a dashed line at the 200 tokens-per-second target". Source check:
   1746 §Summary says Ornith "reached the target of about 200 t/s decode"; the earlier verdicts were "200 t/s is not
   demonstrated for any 35B on this card" and "Probably not" (1630 meta and §9) and "no candidate found" (1702, now
   corrected), so "called out of reach" overstated them and is gone. The thesis that the earlier verdict fell stays
   (1702's correction box and 1746 §Summary support it). Wording changed so that ~200 tok/s reads as a goal, not a
   ceiling: the correction section (target = goal, not a limit; for Qwen on Sly "where we stopped, not a proven
   limit", with 1630 §8's unrun experiments named), the F5 caption, "Where the flag loses" (110.2 is "a measurement,
   not its limit"), Recommendation 5 ("Do not count on ~200 tok/s from this combination as we ran it ... further
   tuning is untested either way"), and the post's closing line ("a different 35B setup did reach our decode
   target"). Ledger #10 relabelled `CLAIMED` (was "MEASURED context"). F5 was re-rendered 2026-11-24 (`figures.py render
   --png`, every `expect` matched) and is `ready`; the figure-review pass below revised its spec again, so `img/` is
   stale until the main session re-renders.

## figures.json pass (2026-11-24)

- `figures.json` written for F1–F5; `python3 bench/core/figures.py check --spec <folder>/figures.json` exits 0 on
  the first run: 37 `expect` checks (27 cell values, 6 stacked totals, 1 ratio, 3 crossings) all match the article,
  no `no expect` warnings, layout passes for the article preset and the F1 `feed-1x1` variant. `render` not run.
- `rounding: half_up`, because the ledger prints `EMULATION` prefill at 100k as 3,679 from a mean of exactly 3678.5
  (half-even would print 3,678). No other printed value sits on a tie.
- No number in the article changed. The figure titles, subtitles and footers print only numbers already in the
  ledger (row FJ1 in sources.md lists them).
- Statistic per figure: mean of `kind=request` rows everywhere; never the aggregate rows' p50 (so 14.22 is never a
  cell value). F5 uses the derived client-clock decode, not the Radiance rows' `decode_tok_s` field (server timing,
  219.9 / 205.4 / 175.2).
- Spec texts that differ from the earlier figures.md plan (to fit the presets): F1 title drops "prefill cost in the
  second panel" (now in the subtitle); F2 title rephrased with the same numbers; F4 tick label "~150 ms expansion
  floor (estimate)"; F5 reference label "~200 tok/s target, called out of reach" (dates stay in the caption;
  relabelled "~200 tok/s target" by owner decision 11, 2026-11-24).
- Done in the embed pass below: the five spec blocks are replaced by the rendered SVGs; post.md names the PNG.

## Embed pass (2026-11-24)

- The main session rendered F1–F5 with `figures.py render --png` (exit 0, every `expect` matched); this pass did not
  re-render. article.md embeds `img/F1.svg` … `img/F5.svg`; each block is now the image (the alt text is the image's
  alt, taken verbatim from `figures.json` / `img/values.md` so the article and the rendered figure carry the same alt)
  followed by a `**Figure F<n>.**` caption. The figure's title, subtitle and footer are in the image, so the caption
  no longer repeats a title line. No separate visible "Alt text:" line: it would print the image alt twice.
- Alt texts changed to the rendered ones: F1 adds "(EMULATION)" and "with 6.6× marked at 10k"; F3 adds the measured
  256-token totals (17.1/4.4, 27.1/16.1, 43.1/34.7 s, all already in the ledger, #FJ1 and the F2 rows). F2, F4, F5
  unchanged. Post alt adds "marked 6.6×" (the feed figure prints it).
- Caption edits, to match what the rendered figures show (no number changed or added):
  F2 says the generation segment is total minus TTFT, `INFERRED`, drawn lighter (the rendered legend and footer say so);
  F3 says each panel has its own time scale and that the lines (mean decode rate) end at or slightly below the
  measured mean totals (the line values at 256 tokens, in `img/F3-table.md`, are 0.0–0.4 s below the dots: averaging
  rates rather than times across 3 requests);
  F4 says one run-wide tokens-per-step value per backend is applied to all three depths (the rendered footer);
  F5 states the client-clock decode definition (the rendered subtitle). (Item 10 was decided later the same day:
  the caption now gives the tag as well.)
- **Feed image observation (main session, no tool change asked):** the 1:1 feed PNG `img/F1-feed-1080x1080.png` is
  about 40% empty space below the bars. Looking at it in this pass: the two bars and the 6.6× label occupy roughly
  y 430–690 of 1,080 px; there is a band of about 160 px between the subtitle and the bars and about 150 px between
  the axis title and the footer. A taller bar band (or a 4:5 crop) would use the frame better; for the owner and the
  figure-tool owners to decide, not changed here.

## Could not verify / discrepancies found

- **Ornith decode tag: article `INFERRED`, sources `MEASURED` (figure-review fact-check issue 14).** 1746 §Summary
  ("219.8 t/s and 13,059 t/s (`MEASURED`)"), 1746 §Results and the skeleton (series-s5-vllm-radiance.md, S5.4 Key
  numbers, "MEASURED, mean of 3") tag 219.8 / 205.0 / 174.5 (and the prefill 13,059 / 8,029 / 5,301) `MEASURED`. The
  article tags them `INFERRED` by owner decision 10: the Radiance rows' stored `decode_tok_s` / `prefill_tok_s` hold the
  engine's server timing (unrounded values such as 224.4279…, means 219.93 / 205.40 / 175.17), and the printed values
  are client-clock rates computed from `gen_tokens`, `ttft_s`, `total_s`. A later errata pass must not "fix" the article
  back to `MEASURED`. OWNER: decide whether 1746 gets a dated NOTE saying so.
- **1746's "4.3x" at 100k** is a double rounding; the article prints 4.2× (see the figure-review pass above). OWNER:
  dated NOTE in 1746.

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

## Figure-review pass (2026-11-24) — fact-check of the figures (VERDICT major) and reader review (VERDICT minor)

Nothing disputed. `figures.py check` exit 0 after the spec edits (render not run, as instructed); `articles.py check`
0 errors, 0 warnings.

**A number changed: the 100k decode ratio 4.3× → 4.2×.** Annotating the 50k and 100k ratios on F1 (reader issue 4)
made the tool compute the 100k ratio from the unrounded means: 67.2733 ÷ 15.8400 = 4.247 → 4.2×; `check` stopped with
exit 5 against the article's 4.3×. The 4.3× was a double rounding (67.3 ÷ 15.8 = 4.26), inherited from 1746 §What moved
the needle ("6.6x / 6.0x / 4.3x"); the earlier ledger's "unrounded 4.25" was the 2-decimal form of 4.247. Under owner
decision 10 (the text says what the figure computes) the article now prints 4.2× in all eight places, with a one-line
rounding note under the key table (67.3 ÷ 15.8 = 4.26 vs 4.247). The other ratios and percentages do not move (6.6,
6.0, 3.9, 1.7, 1.2, −13.8 / −21.5 / −13.7 recomputed from the unrounded means). OWNER: 1746's "4.3x" needs a dated
NOTE in an errata pass (this writer may not edit it).

**Must-fix 1 (generation time tag):** article.md "Why it matters" now tags 15 s / 2.3 s `INFERRED` (difference of
measured times per request, then the mean), as F2 draws it; ledger #32 provenance changed.
**Must-fix 2 (F5 footer legend vs the CLAIMED target line):** spec-only fix (b): the footer now states the legend
itself ("INFERRED: hollow dots and mean ticks (from measured times) · dashed line: the owner's ~200 tok/s target
(CLAIMED), not data"), which suppresses the tool's generic "dashed/lighter = INFERRED" key; the reference label reads
"~200 tok/s target (CLAIMED)". The underlying tool behaviour stays a tool issue (below).
**Should-fix 3 (scope of "reached ~200"):** heading "… on this card at 10k and 50k"; correction section adds "above
the target at 10k and 50k, below it at 100k"; Recommendation 5 rewritten with 219.8 / 205.0 / 174.5 tagged `INFERRED`;
post "… at 10k and 50k context". Ledger R27.
**Should-fix 4:** Appendix C tags our 219.8 `INFERRED`; its header now "All `CLAIMED` unless tagged".
**Should-fix 5:** F1 and F2 captions tag every ratio and percentage `INFERRED`.
**Should-fix 6:** F2 title "3.9× faster"; footer names the ratios INFERRED.
**Should-fix 7:** feed subtitle tags 13.8% INFERRED; feed footer adds the drafter (7 draft tokens) and one request at a
time; feed alt and post alt match (also reader issue 2).
**Should-fix 8:** F5 subtitle names the MTP head with 3 draft tokens; footer and caption list the drafter among the
differences.
**Should-fix 9:** F1 subtitle starts "Qwen3.5-35B-A3B MXFP4".
**Should-fix 10:** F2 legend "generating the rest of the 256 tokens"; caption "generation time (tokens 2–256 …)".
**Should-fix 11:** F3 lead-in tags the TTFT differences and per-token savings `INFERRED`.
**Should-fix 12:** figures.md now points to `figures.json` for every title, subtitle, footer and alt, and quotes them
only where a choice is explained.
**Should-fix 13:** item 11's stale sentence replaced.
**Should-fix 14:** recorded below under "Could not verify / discrepancies".
**Should-fix 15:** chose the inline tag: the correction section's first mention reads "the owner's target (`CLAIMED`:
a stated goal, not a measurement)"; the F5 caption and figure label carry `CLAIMED` too. OWNER: iron rule 1 defines
`CLAIMED` as external with a source; an owner's goal is neither measured nor external. If you prefer "target (a goal,
not data)" without a provenance key, change the correction section, the F5 caption, the F5 `refs` label and
provenance, and ledger #10 together (the tool requires a provenance on every `refs` entry, so the spec would need
another key; a tool question).
**Should-fix 16 (F5 label beside the target line):** tool issue (below). The axis is now 140–240 (reader issue 10),
which widens the spread; whether the 174.5 label still lands right of the 200 line shows only after the re-render.

**Reader review (figures), per issue:**
1. F2 colours: segments now `accent3` (prompt) and `accent2` (generation); grey and blue keep meaning the backends;
   caption says the segment colours mark phases. Ornith in F5 moved from `accent1` to `accent5` for the same reason.
2. Feed conditions: fixed (fact-check 7).
3. "INFERRED" in the feed label: kept, because owner decision 10 asks the figure to say what is computed; the label
   now reads "6.6× faster (INFERRED, ratio of means)" and the feed footer explains "INFERRED = computed from measured
   means". F1's footer carries the same key. Partly applied.
4. Ratios at 50k and 100k: annotated (6.0×, 4.2×); see the 4.3 → 4.2 change above.
5. Prefill percentages: annotated on the triton_unfused prefill bars via `pct_change` (−13.8 / −21.5 / −13.7,
   printed with a hyphen-minus by the tool).
6. "ctx 262,000" → "window 262,000"; footer names "DFlash drafter (speculative decoding), 7 draft tokens · one request
   at a time".
7. 50k label detached from the bar end: tool issue.
8. F2 prompt-time cost not readable: the form takes no segment labels (tool issue); the extra prompt time 0.28 / 2.85 /
   4.22 s is now in the F2 footer and caption.
9. F3 axis labelling: footer explains that the legend's "model" lines are an estimate; caption says the 10k crossing
   sits at the left edge because the lines start 0.28 s apart. The y-axis title, the formula on the x-axis label and
   the word "model" are hardcoded in the form: tool issue.
10. F5 scale and label placement: axis domain 140–240 (caption states it and that the scale is not F1's); label
    placement is a tool issue.
11. F5 key mismatch: the footer now names hollow dots and mean ticks as INFERRED and the dashed line as the target;
    drawing mean ticks solid is a tool issue.
12. Ornith per-request values: new table in Appendix A (9 rows; TTFT, total and prompt tokens `MEASURED`, rates
    `INFERRED`), ledger R24.
13. F4 floor on every depth: the reference is now a line across the plot at 150 ms, and the caption says why it
    applies at every depth.
14. F5 alt starts with the model and engine.
15. F1 prefill rep dots removed (spread printed in Appendix A; caption says so).
16. One INFERRED convention across forms: tool issue; each footer written in this pass names its own marks.
Reader questions: drafter and concurrency now on F1 (both variants); F3 lines were not extended past 256 tokens (no
measured reply was longer; a longer line would be a projection beyond the data, and Limits already states the
direction); F5 scale difference stated in the caption.

### Figure tool issues (for the owner)

RESOLVED 2026-11-24 except reader 3. The owner approved the fixes; `bench/core/figures.py` was changed (uncommitted on
branch figure-tool-fixes at the time of this pass; record `notes/tmp/2026-11-23-0801-e67339d6/67-opus-figure-tool-fixes.md`),
and this folder's texts were aligned with it in the tool-fix pass below.
- RESOLVED (fact-check 2, reader 11, reader 16) Reference lines and ticks are thin solid `--ink2`, never the INFERRED
  style, and their label prints their provenance; `dot_strip` mean ticks are solid; one INFERRED key text for every
  form ("dashed or hollow marks = INFERRED (computed, not measured)").
- RESOLVED (fact-check 16, reader 10, reader 7) Value column: values beside rep dots or crossed by a reference print
  in one column right of the plot (F1 decode panel, F5).
- RESOLVED (reader 8) `stacked_split` takes annotations; F2 now prints the extra prompt time under each
  `triton_unfused` bar.
- RESOLVED (reader 9) `crossing` draws a y-axis title, takes `y_title` / `n_title` / `line_label` from the spec, and
  the legend reads "(estimate, INFERRED)"; the formula is no longer hardcoded on the x axis (F3 carries it in the
  footer).
- OPEN, owner declined (reader 3) Plain-language "computed" instead of the INFERRED tag on a feed variant: the owner
  decided the tags stay explicit (owner decision 10).
- RESOLVED `pct_change` and every negative value print a true minus ("−13.8%").

## Tool-fix pass (2026-11-24) — footers, alt texts and captions aligned with the fixed figure tool

Task: align the hand-written figure texts with the fixed `figures.py` (list in
`notes/tmp/2026-11-23-0801-e67339d6/67-opus-figure-tool-fixes.md`, section "Hand-written footers, alt texts and
captions that now duplicate or contradict the tool"). No number changed. `figures.py check` exit 0 (F1 18, F2 9, F3 9,
F4 6, F5 3 expect matches); scratch render `--png --out bench/core/tmp/s54-footers` exit 0, no warnings; the
article's `img/` was not written and is stale against the spec until the main session re-renders.
- F1: `expect` for the prefill changes written with the true minus ("−13.8%" etc.), as the figure now prints; texts
  unchanged (nothing contradicted).
- F2: three `difference` annotations under the `triton_unfused` bars ("+0.28 s / +2.85 s / +4.22 s prompt time with
  the flag (INFERRED)", `expect` checked, ledger T1); footer clause "and the flag's extra prompt time, 0.28 / 2.85 /
  4.22 s at 10k / 50k / 100k" dropped; alt text (spec and article.md) names the three annotations; caption says they
  are printed under the flag's bars.
- F3: footer lost 'Lines ("model") are an estimate, INFERRED' and now reads "Lines: T(n) = TTFT + (n − 1) / decode,
  from the mean TTFT and mean decode rate, assuming a constant rate and a cold prompt · dots: MEASURED means of 3
  requests · …". Decision: the formula goes in the footer, not `n_title`, because the footer already states the
  assumptions and the axis title stays short; the defaults for `y_title`, `n_title` and `line_label` are kept. The
  footer no longer names INFERRED (the legend does), so the tool appends its key "dashed or hollow marks = INFERRED
  (computed, not measured)", which is true of the dashed lines. Caption: "The legend calls the lines "model"" became
  "The legend marks the lines "estimate, INFERRED" … (drawn dashed; the formula is in the figure's footer)".
- F4: footer "INFERRED (all bars, lighter; the dashed line)" → "INFERRED (all bars, drawn lighter)"; the line clause
  keeps only what the label does not say (640 GB/s CLAIMED bandwidth, full efficiency, every depth). Alt text: "a
  dashed line at 150" → "a line at 150 across all rows marking the estimated expansion floor". Caption: "A dashed
  line" → "A thin line".
- F5: footer "INFERRED: hollow dots and mean ticks … · dashed line: the owner's ~200 tok/s target (CLAIMED), not
  data" → "INFERRED (hollow dots, and the means): client-clock rates computed from measured times · line at 200: the
  owner's target, not data" (the label already prints "(CLAIMED)"; the solid tick is no longer called an INFERRED
  mark, the values stay INFERRED under owner decision 10). Alt text and caption: "dashed line" → "line" / "vertical
  line at 200".
- post.md: unchanged; its alt text and image note did not describe a changed mark. The post image (F1 feed) changes
  only in layout (value column) after the re-render.
- OWNER: the main session re-renders `img/` (`figures.py render --png`); the PNG of F2 will grow taller (one
  annotation line per depth).

## Cut candidates (for the condense pass; not applied)

### From the figures reader review (2026-11-24), copied, not applied

- article.md F4 and its caption: F4 is F1's decode bars inverted and scaled by a near-constant (2.88 vs 2.95); its only
  new content is the ~150 ms floor, which could go into the arithmetic table that already holds ~150 ms vs ~173 ms.
  About 90 words plus a figure. Keep it if the floor line is meant as the visual proof of the mechanism.
- article.md F2 or F3: F3's 256-token dots repeat F2's totals. If one goes, F2 is the more replaceable, provided F3
  gets the TTFT offsets (now in F2's footer and caption). About 70 words. The reviewer lists it, does not demand it.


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

## Condense pass (2026-12-01)

- **Word count:** `article.md` body trimmed from 6,660 to 3,866 words (target 3,500–4,200); appendices 1,471 → 1,328 words; `post.md` unchanged (274 words / 1,584 chars). Meta updated to `updated: 2026-12-01` (`version: 1`, `published: none`).
- **Preserved intact:** pyramid entry (headline, subtitle, byline, stack line, disclosure, summary, key table + footnote), all 5 rendered figures (`F1`–`F5`, verbatim alt texts kept, captions tightened while retaining every figure-review clause), Appendix A (with `1 + 1,518 ÷ 807 = 2.88` and `1 + 1,734 ÷ 888 = 2.95` moved beside the counters), and Appendix B.
- **Cut list applied:**
  - Removed `"Other defaults that cost us, and one setting that bought nothing"` (dropped the 27B/fp8-KV detour; kept one concise Radiance headroom sentence in Recommendation 5 noting the `96` MiB default left `113` MiB free at peak).
  - Condensed the verdict section around `F5`, keeping the core reversal, why it is not an apples-to-apples comparison, and the dated correction made while trimming timestamps (`16:30`/`17:02`/`17:30`/`17:46`) and FP8 search-miss prose.
  - Deduplicated repeated mentions of `13.7–21.5%` prefill slowdown (kept in Summary `#9`; removed from Results heading, Where-it-loses, and Recommendation 2).
  - Tightened `"Why it matters"` overlap with Appendix D, MTP bullet (`three boots` + source comment), Method's `"What was discarded"` paragraph, prose across Setup/Method/Results/Why-it-happens/Limits/Recommendation/Reproduce, shrunk Corrections to `"None yet."`, trimmed Appendix C to `Capicua25x` only, and tightened Appendix D to 6 terms not already defined inline (`Hybrid model` dropped).
  - Removed `2026-09-12` and `16:30`/`17:02` from the Provenance footer.
- **Owner-approved edits applied:**
  - **Decision 2 (speed-only):** removed the earlier draft placeholder near the correctness limit while retaining the speed-only correctness caveats in subtitle, Summary, Limits, Recommendation, and `post.md`.
  - **Missing S1.1 / S5.2 links:** replaced `[METHOD-ARTICLE-LINK]` and the next-article references in Reproduce and the stack line with plain `"forthcoming"` text (no placeholder brackets or planning IDs).
  - Kept the 3 personal-identity placeholders (byline name, hardware/affiliation disclosure, editor line) until publication prep resolved them (`Dajka Péter / dp-craft`, `Peter Dajka`).
- **Ledger (`sources.md`):** removed rows `#34`, `#74`, `#82`–`#86`, `#88`, `#90`–`#93`, `#99`, `#102`, `#111`–`#112`, `R11` (and `0912` abbreviation); removed `32,511 of 32,624 MiB` from `#89` (leaving `113 MiB free at peak`); copied `#34`'s source/provenance into `#114` (`32`, Appendix D). No remaining number's value, rounding, or provenance changed.
- **Checks:** `python3 docs/articles.py check docs/articles/s5-4-one-vllm-flag-moe-decode-gap` → `OK: 0 errors, 0 warnings` (`OWNER markers 3`); `python3 bench/core/figures.py check --spec docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.json` → `OK (nothing written)`.

## Version 2 rewrite (2026-12-02 — human-first essay pass)

- **Metadata:** `version: 2`, `updated: 2026-12-02`, `published: none`.
- **Structure & Screen 1:** Replaced the screen-1 stack wall, top disclosure blockquote, `## Summary`, `> Where we started`, `## Why it matters`, `## Setup`, and `## Method` telemetry blocks with: `# One vLLM Flag Took a 35B-A3B MXFP4 MoE from 16.6 to 110.2 tok/s on One AMD R9700`, subtitle, byline `*Peter Dajka · 2026-12-02 · independent, self-purchased hardware*`, 3 short narrative paragraphs, and ONE 6-row Unified Key Results Table naming `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` with uniform columns across `10k` / `50k` / `100k`.
- **Body flow & readability:** Followed cause-and-effect order (`Decode Jumped 6.6× at 10k and 4.2× at 100k` + `F1` → `Prefill Slowed at Every Depth, Moving Break-Even to 7–88 Tokens` + `F2`/`F3` → `KV Capacity Grew by Nearly Half with Over 1 GiB VRAM Free` → `Why It Happens: EMULATION Expands All 256 Experts Every Step` + `F4` → `When a Different 35B Stack Reached ~200 tok/s (and Corrected Our Verdict)` + `F5` → `Where the Flag Loses — and What to Run`), preserving all 5 rendered SVG figures (`img/F1.svg`–`img/F5.svg`), verbatim alt texts, exact log grep strings, and the non-DFlash `cudagraph_capture_sizes` (`1`, not `8`) warning.
- **Provenance & clutter cleanup:** Stripped all inline uppercase `MEASURED` / `INFERRED` / `CLAIMED` tags and ordinary-number backticks from body prose, using plain-English qualifiers (`derived from unrounded means`, `estimated`, `press-listed`). Moved provenance policy (`"the repository's number ledger"`, never literal `sources.md`), compact hardware/stack table, workload/discarded-runs method note, and full Disclosure into bottom `## Methodology, Hardware & Disclosures`, followed by `## Corrections`, `## Reproduce`, and verbatim `## Appendix A`–`D`.
- **Ledger & manifest sync:** Added `V1` (`2026-12-02`) and `V2` (`~143k` / `~1.5 GiB` KV footprint derivation) to `sources.md`; synced `figures.md` section pointers and `post.md` (`1,450` chars / `226` words, 0 backticks, 0 `INFERRED` tags, 2 hashtags, canonical URL `https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/`). Zero owner-identity placeholders and zero link placeholders remain (`article.md` body: `2,687` words, appendices: `1,301` words, numbers checked: `356`; `articles.py check --publish`: `OK: 0 errors, 0 warnings`).
