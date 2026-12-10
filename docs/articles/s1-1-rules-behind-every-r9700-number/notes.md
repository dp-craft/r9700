# S1.1 notes — eight rules for benchmarking on one R9700

## Story brief

**Reader and decision.** A practitioner who runs or publishes local-LLM benchmarks, and every reader of the three
live articles (27B engine journey, the one-flag MoE article, the free-local-model article) who clicks "how I
measured". Their decision: whether to trust a speed number from this site (or anyone's), and which checks to copy
into their own runs.

**The answer in one sentence.** A tokens-per-second number from this card is only usable with its build, a curve over
at least four depths on a conversation that grows, a memory sample taken during the run, proof that the card was
free and a run that finished; each of those failed for me at least once, and each failure left a check that now runs
before, during or after every measurement.

**Headline numbers (five to seven), with sources.**
1. Depth: llama.cpp 901 vs hipfire 469 tok/s at 18K, 594 vs 80.5 at 73K (1.9x and 7.4x derived) — hipfire final
   analysis §3.2 (worked example, links the 27B engine-journey article, which draws it).
2. Conversation: time to first token 14.3 s on turn 9 of a growing conversation at 131K (115,280 cached) against
   90.5 s for a cold 135.7K prompt (6.3x derived) — committed rows of campaign 2026-10-22-1406 (F3, new).
3. Cache that dies at the agent switch: a 400-character follow-up took 52.4 s, the same as a 53.4 s cold first turn —
   hipfire §3.6.
4. Memory: KV per token assumed 260 KiB, actually 64 KiB for the hybrid 27B (derived from GGUF geometry); the
   corrected 29.0 GiB at 200K had no sample — 27b-maxctx-f16 banner. Sampled counter-example: host memory 1.5 to
   2.8 GiB in every configuration, even the 35B with 5.4 GiB VRAM free — hardest-tasks §Health (F4, new).
5. Card not mine: a 114,688-token window refused with 4.35 GiB of KV memory while another session's llama-server
   held VRAM; booted on a clean card with 5.50 GiB and a 138,416-token pool — window-budgets §2c and methodology note.
6. Silent failure: llama-swap held 30,343 of 32,624 MB while hipfire paged, nothing in any log; 7 of 19 draft-free
   boots faulted with /health ok — hipfire §5.3, §4.1.
7. Versions: the same ROCm build directory named b1295 in one July report and b9950 in two others; in October the
   llama.cpp ROCm binaries resolved ROCm 10.0 libraries while 10.1 was active — CANDIDATES errata, rocm 10.1 report.

**Arc.** What I expected: that a careful single measurement per configuration, written up the same day, would hold.
What happened: across July to October, the dated incidents in Appendix A (nine rows; the count is not printed as a hook) where a
conclusion was wrong for a reason outside the model: a label, a depth, a cache shape, a calculator, another process, a
health check, an interrupted boot, an inference written as a cause. Why: each is a mechanism (RUNPATH set at link
time; power-law decay with different exponents; one-sequence prefix cache; hybrid KV; free-memory-sized KV pools;
paging allocators; health endpoints that never touch the GPU; EXIT traps). What follows: eight checks, most of them now
emitted by one campaign generator, plus a checklist a reader can apply to any number.

**Figure plan.**
- F1 (hero, Mermaid flowchart): the path a number takes on this card, one box per rule, in section order. Question:
  "what has a number passed before it reaches an article?"
- F2 (data, lines, figures.py; revise 2026-12-10, replaces the draft's Mermaid flowchart of `gpu_exclusive.sh`): the
  two depth curves of the hipfire comparison as the report's tables print them, hipfire at four depths, llama.cpp at the
  two it prints. Question: "what does the depth curve show that one depth hides?"
- F3 (data, paired_bars, figures.py): cold prompt vs growing-conversation turn at ~131K-136K, time to first token,
  mean of 2 requests each, rows of campaign 2026-10-22-1406. Question: "how much does the request shape change the
  number?" Feed variant for the post.
- F4 (data, paired_bars, figures.py): sampled peak VRAM and host memory (GTT) for the six thinking-budget-4,096
  configurations of the July 128K coding test, from the campaign digest table (summary.md). Question: "what does a
  sample show that a calculator cannot?"
- Small tables in the story: the stack today vs the published articles; the three provenance words; one build, three
  names; the depth pair; warm vs cold pairs; what the logs said vs what was happening; runs set aside.

**Appendix.** A: every rule with its repository rule number, incident date, report, guard. B: the current models and
exact ids. Bottom sections: How I measured (setup), Sources (GitHub links), Reproduce, Glossary, Corrections,
Disclosure.

**Interesting but unused (owner may overrule).**
- July "ROCm ~92x slower prefill" (8 vs 756 tok/s) that later did not hold (CANDIDATES §7): a cautionary rule-2/3 tale,
  but the 27B article already tells the ROCm dead end and S1.2 owns broken instruments.
- The 51 to 99-token prompts that made prefill look like 200 tok/s (serving-substrate summary): an instrument problem,
  left to the broken-ruler article.
- The official ROCm 7.2 llama.cpp tarball silently running on the CPU (tuning-optimum): same reason.
- hipfire's 1.9x run-to-run decode spread from power management (§4.3): a strong reps argument, but no rule in the
  set covers reps directly; parked.
- vllm-radiance finding 24 (prefill rate not comparable on a cache hit): instrument territory.
- Window-budgets script bugs (`docker run --rm` destroyed logs; field-name mismatch): a rule-6 story (tools first);
  rule 6 is a working rule, not a measurement rule, so it stays out.
- The 2026-07-15 orphaned llama-server and the 0.603 interrupted reply: CLAUDE.md-only incidents, reserved for the
  "GPU is not yours" article.

**Selection test applied.** Each kept incident passes at least two of: changes what the reader runs (gate, depth,
conversation probe), contradicts an assumption (a build directory name is the build; "no error" means clean; a
setting called prompt cache is a prefix cache), a transferable mechanism (RUNPATH, power-law decay, paging
allocators), an hours-costing trap (health check, refused boot), reproducible with one command (gpu_exclusive,
readelf, capture_engine conversation).

## Why the story runs long

Owner decision 2026-12-10 (task line, item 5): detailed rather than concise; each rule's incident told in full (what I
saw, what I believed, how it was caught, the mechanism, the guard and how it is run). Eight rules at roughly 450 to 600
words each plus the box puts the story near 5,000 words. Depth comes from the mechanism and the narrative; numbers per
paragraph stay within the readability gate and full tables sit in the appendix.

## Defaults and owner decisions used

- Owner release 2026-12-10: S3.0 is decided; the July articles are a corrected archive, never published. Not mentioned
  in the story at all (the story does not need them).
- Repository public (https://github.com/dp-craft/r9700): links go to GitHub `blob/main` / `tree/main`.
- Disclosure: plan §2.8 elements, truthfully stating that an LLM agent drafted from the owner's reports and the owner
  edits and owns the text.
- Post image: F3 feed variant (1080x1080); the owner may choose "no image".
- Stack "today" column queried on 2026-12-10 (os-release, uname, /opt/rocm, hipconfig, clang, dpkg mesa, swapon,
  `readlink` of the two `latest-*` build symlinks, which is a path lookup and not a read of build data). Engine and
  image pins from committed files only (`git show HEAD:stack/serve/images.conf`, HEAD `docs/guides/vllm/versions.md`,
  HEAD `stack/serve/radiance/UPGRADES.md`, HEAD `stack/serve/vllm/UPGRADES.md`).

## Owner items

- OWNER: CLAUDE.md fixpoint says Mesa/RADV 26.2.4; `dpkg` today reports `mesa-vulkan-drivers 26.2.6~kisak1~r`. The
  article prints 26.2.6 as queried; the fixpoint is stale (not edited).
- OWNER: CLAUDE.md says swap "recommended off"; today the 4.7 GiB partition `/dev/sdb6` is active with about 826 MiB in
  use. The article prints both facts. No reason for the recommendation is given in any source I read, so the article
  gives none.
- OWNER: `docker images` lists `ghcr.io/slybase/vllm-sly-radiance:1.15.1-rocm10.1` locally, and there is uncommitted
  work under `campaigns/perf/2026-11-28-1007-*` and in `stack/serve/vllm/`. The article prints the committed pin
  (1.14.1) as current. If 1.15.1 is promoted before publishing, the stack table needs one cell changed.
- OWNER: `docs/guides/GUIDE.md` still pins b9949/b9950 and `/home/dev/models/gguf` (CANDIDATES errata). The article
  does not link GUIDE.md for versions; it links the pinned image file and the version matrix instead.
- OWNER: native Radiance 2.3.0 is untested with Ornith 1.5 (radiance UPGRADES, 2026-11-27). The free-local-model
  article ran Ornith 1.5 on 1.16.0. The stack table says so by column; nothing claims 2.3.0 runs Ornith.
- OWNER: the 2026-09-12 window-budgets report says another session's llama-server was "user-reported"; the article
  says "I noticed" (first person, the owner is the user). Confirm the phrasing.

## Could not verify

- Whether the July 2026-07-10 report's "lemonade b1295" build really is the `b9949-rocm` directory rests on the
  CANDIDATES errata line (p01 #7); I did not open build directories (never-read rule).
- The rule-15 contention incident: the hipfire report §5.3 says llama-swap held 30,343 of 32,624 MB; CLAUDE.md rule 15
  and the header of `gpu_exclusive.sh` describe a 4.4 GB residency against a ~19.4 GB working set with ~27 GB held by
  llama-swap and a discarded concurrency sweep. They may be two moments of one day or two incidents. The article uses
  only the report's statement (skeleton: doc-backed only).

## Inconsistencies found between sources

- `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/vram.jsonl` holds 21 load rows for 14
  configurations. The digest (`summary.md`, and the report's §Health) takes one row per configuration, the last one.
  For `q5-d128-f16-rb16384` an earlier load row shows a peak of 32,037 MiB VRAM and 2,836 MiB GTT, above the reported
  31,918 / 2,841 for VRAM. The article therefore avoids the exact 31,918 and says "about 98% of the card", which holds
  for both (97.8% and 98.2%), and F4 shows only the six budget-4,096 configurations, as printed in the digest.
  For those six, earlier load rows exist too (e.g. `un-d128-f16-rb4096` 30,322 / 2,030 against the digest's
  29,809 / 1,825); the digest's choice of the last row is not documented in the report. Worth a NOTE in the report.
- `gpu_peaks.json` of the same campaign lists 13 runs and omits `q5-d128-f16-rb16384`.
- Skeleton: Radiance "1.16.0 vs 1.17.0, fix first". Settled from committed files: 1.17.0 was promoted 2026-11-08,
  superseded by 2.3.0 on 2026-11-27 (radiance UPGRADES, images.conf, versions.md lead row). Sly is 1.14.1 since
  2026-11-27 (vllm UPGRADES, images.conf). The skeleton's "Sly 1.9.1" is the stack the published articles ran.
- Skeleton outline item 3 says "link the published assumptions-vs-reality"; that article was never published (owner
  2026-12-10), so the rule-1 incident is told from the quality-tuning report itself.
- Skeleton Key numbers list "hybrid KV 64 KiB/tok vs 260 assumed" as INFERRED (GGUF geometry); kept with "derived"
  wording.

## Readability warnings kept

None. After the 2026-12-10 revise, `articles.py check` reports 0 errors and 0 warnings. Story prose 4,741 words at 2.2
numbers and 0.4 code spans per 100 words; 4 figures embedded (1 Mermaid, 3 rendered); 8 tables in the story. The story
grew by about 700 words: the owner asked for detail, and the fact-check's MISSING items and the reader's "say what a
session is" and "say why it is a risk" requests are all additions.

## Do-not-claim check (skeleton, item by item)

- Rules prevent all errors: not claimed; the short version, the limits section and the closing say the opposite.
- CLAUDE.md-only incidents (2026-07-15 orphan, the 0.603 interrupted reply): not told. The llama-swap GET unload and the
  hipfire two-process shape are described as behaviour of the committed script, with no incident attached.
- Swap as "none": not given. Today's state (a 4.7 GiB partition, active) is printed; the July "no swap" is not repeated.
- The 164k projection: values not printed; described as derived from a fit over 18K-73K, 2.2 times past the last point.
- GUIDE pins (b9949/b9950, `/home/dev/models/gguf`) as current: not printed as current; b9949 appears only as the name of
  a July build directory, b9950 only as the July build of the published articles.

## Owner release applied

- The July articles are not mentioned (owner item 1).
- The three live articles are linked as worked examples, not retold: depth curves and the hipfire figure, the Sly fault
  with the health endpoint, the warm-prefix 13.7x (27B engine journey); the first test that was wrong (one vLLM flag);
  the four excluded sessions (free local model). Reader names follow them: llama.cpp, hipfire, vllm-radiance, Sly vLLM
  ("the Sly image"), native Radiance; Qwen3.8-27B, Qwen3.6-27B, Qwen3.5-35B-A3B, Ornith-1.5-35B-A3B.
- Rules 16 to 19 read from CLAUDE.md: 16 and 17 have doc-backed incidents (hipfire depth table; hipfire two-agent cache)
  and get sections; 18 has the 2026-10-22 aborted boot; 19 has no incident in any report, so it appears only in Appendix A.
  Rule 15 (allocator-dependent silence) gets its own section from hipfire §5.3 and §4.1.
- The hook's count placeholder is dropped; the title's "eight" is the number of rule sections in the article.

## Cut candidates

- The tags table in the provenance section could move to the glossary if the section runs long.
- The warm vs cold table in the conversation section repeats the 13.7x that the 27B article prints; it could shrink to
  one sentence with a link.
- The rule-18 table of runs set aside (three rows) could become one sentence.
- Appendix B (model ids) duplicates CLAUDE.md; keep only if readers ask.

## Revise 2026-12-10 (version 1, fact-check 02 and reader review 03)

**Fact-check issues applied:** 1 (ROCm row: the July build, the 27B article's 8 tok/s dead end), 2 (the rerun's sentinel
was disabled by a script bug), 3 (tally: two campaigns and a smoke boot, three serving boots), 4 (Appendix A: the
launching session), 5 ("the same symptom as the hipfire case"), 6 (F4 caption: one boot per configuration, earlier
boots higher by 0.7 GiB at most; prose "about 5 GiB"; F4 title keeps the digest's 5.4 GiB with the footer naming the
digest), 7 ("the three other articles on this site", no "published"), 8 (b11448 in November), 9 ("under 1 GiB in use"),
10 ("means of two requests, within a second of each other": 90.83/90.20 and 14.32/14.22), 11 (both July reports
linked), 12 (36K stated as the rule's figure), 13 (F4 labels `UD-Q4_K_XL`, `35B-A3B UD-Q4_K_M`; F3 footer prints both
cold token counts). No fact-check issue is disputed.

**Fact-check MISSING items taken in:** the ±27% repeatability at 73K and the medians of five (depth section); hipfire's
1.9× run-to-run decode spread from power management (depth section, as the argument for repeats); the single-conversation
cache working on hipfire (conversation section: the failure is the second conversation); Radiance 2.x's integer KV cache
and YAML config (the box, under the stack table); the Ornith 1.5 run at 32,511 MiB peak with 113 MiB free, not
desktop-safe (the box, as the desktop's measured consequence; it also answers reader issue 26). Nothing parked: all five
strengthened a rule's story.

**Reader issues applied:** 1 (the 98% is a different configuration, budget 16,384, not drawn in F4; "fit" qualified with
the 2.8 GiB of host memory and "no margin"; Appendix A rule-13 sentence likewise), 2 (The box explains agent sessions,
llama-swap and the campaign script tied to a session; the glossary's llama-swap entry too), 3 (RUNPATH table has the
system row, 10.1 against 10.0), 4 (the n=1 point leads), 5 (the vLLM-flag paragraph cut), 6 (the risk's mechanism: no
swap in July, pinned host memory, the report's word "freeze"), 7 (36K as the rule's figure), 8 (the How-I-measured
stack table replaced by a table of the exact ids the box's table abbreviates), 9 (swap: none in July, not recorded
since; said as a gap), 10 (Figure 2 Mermaid cut; GET and the minute wait in prose), 11 (F1 kept, orchestrator
decision), 12 (new F2: the depth lines), 13 ("the exponent is the headline and the four points are the evidence"), 14
(heading now "A cache that kept one conversation failed for two agents…", and the first paragraphs say the two-agent
probe is the hand-built part), 15 (30,343 MiB), 16 (`b1295` and `b9950` named), 17 (POST 405, quiet curl, the
consequence), 18 (a cause is none of the three words; the Provenance paragraph uses the same three), 19 (Provenance as
a list without the number string), 20 (Appendix A report column linked), 21 (glossary pointer after the short
version), 22 (n=2 clause), 23 (not applicable in the tool, noted in figures.md), 24 (post: "about the same size"), 25
(four of the eight guard paragraphs open differently now), 26 (the Ornith case; no idle VRAM figure exists in a committed
report, so none is printed).

**Reader issue applied in part:** 24 asks for the depth (131K) in the post's first line; the post rule allows two
numbers and the post already carries 14 s and 90 s, so the first line says "deep in a long coding context" and the alt
text carries the depth.

**Reader questions without a source, not answered in the text:** how the 26,000 floor was chosen (the script's constant;
no source says why), the time a full campaign costs (no committed figure), the drift tolerance (a per-spec parameter,
`tol_pct`; the text says "past a tolerance").

**Cut list from the reader review:** applied: Figure 2 Mermaid, the second stack table, the vLLM-flag paragraph, the
Provenance number string. Not applied: Figure 1 (orchestrator: keep the hero), the FP8 paragraph (kept: it is why the
fastest setup in the 27B article runs 4-bit weights on 8-bit units, which the reader of that article will ask).

**Owner items added by this pass:**
- OWNER: the meta blocks of S4.0, S5.4 and S6.2 say `published: none` while the articles are live on the site. This
  article says "on this site" and never "published"; when the three are announced, their meta blocks and
  `docs/articles.py index` need the date (fact-check issue 7).
- OWNER: swap is not recorded in any report from September on, and `gen_campaign.py` writes kernel, Mesa and ROCm
  into the run metadata but not swap. The article says so as a gap; adding `swapon --show` to the metadata is a tool
  change for the owner to decide.
- OWNER: the hardest-tasks digest takes the last load row per configuration without saying so, and `gpu_peaks.json`
  lists 13 of 14 cells; a NOTE in the report is warranted (fact-check, outside this article).

**Numbers changed against the draft:** "about 826 MiB" → "under 1 GiB"; "5.4 GiB of VRAM to spare" (prose) → "about
5 GiB" (F4 title unchanged); "30,343 MB" → "30,343 MiB"; "one fault in 57 requests" → "… over three serving boots";
"b9950 in July, b10909 in September" → "+ b11448 in November"; "not used" (ROCm row) → "about 8 tok/s" dead end.
Added: 32,511 MiB, 113 MiB, 405, 26,000 MiB (prose), `b1295`/`b9950`, ±27%, ±3%, 1.9× (16.2 to 30.4 tok/s), 15,611
and "all but 15", under 3 s, 33 to 35 s, 260.5 and 108.7 at 37K and 55K (F2), 0.7 GiB, "five of the six", 2.x, 10.1
(table row), 135,692 (F3 footer). Removed: none other than the 826 and the "another session's" wording in Appendix A.
