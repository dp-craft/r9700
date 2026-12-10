# Article plan — next steps and improvement ideas (handoff, 2026-11-23)

> **Superseded 2026-12-10 as the entry point for article work.** Current state and next steps: the "Status
> 2026-12-10" paragraph at the top of `2026-11-23-0830-article-series-analysis.md` and the private launch plan
> `2026-12-01-1257-publishing-and-article-remediation-plan.md` §0. The desk items and GPU nights below were not
> re-checked on that date.

This file is the entry point for the next session. It says what is done, what the owner decided, what to do next and in
what order, and which tool or process changes would make the work cheaper. It is a plan: nothing in it is an article.

Read with it: `2026-11-23-0830-article-series-analysis.md` (the plan: series, tiers, publishing order), the seven
`series-s*.md` files (one skeleton per article) and `2026-11-23-0830-skeleton-pass-findings.md` (errata and tool gaps).

## 1. State at handoff

| item | state |
|---|---|
| Series plan | 7 series, 23 articles plus one revision item (S3.0) |
| Writable now, no GPU | 13 articles (tier A): S1.1, S1.2, S1.4, S2.1, S3.1, S4.1, S4.2, S5.2, S5.3, S5.4, S6.2, S7.1, S7.2 |
| Need a measurement first | 9 articles (tier C): S2.2, S2.3, S2.4, S3.2, S4.3, S5.1, S6.1, S6.3, S7.3 |
| Need a findings note first | 1 article (tier D): S1.3 |
| Errata pass on the source reports | done 2026-11-23: 29 docs, two independent reviews; `CANDIDATES.md` §4 tags each entry |
| Index and catalog | current (`catalog.py stale` prints nothing) |
| The four published articles | **done 2026-12-01 (S3.0):** dated corrections added to the 3 kept articles + LinkedIn updates (all <2,220 chars), duplicate `reasoning-budget-and-how-we-know.md` archived, batch fact-checked; live LinkedIn edit-or-comment pending owner call |
| Skeleton updates after the errata pass | done by three workers, then reviewed by three independent readers against the source reports; 39 issues found (12 major), all applied the same day |
| Follow-up corrections from that review | six source reports corrected again (section 2, item 7) |

## 2. Owner decisions of 2026-11-23

1. The four published articles get fixed, in a new session.
2. `CLAUDE.md` "New-model benchmarking": Ornith peak VRAM corrected to 24.8 GiB (25,400 MiB). Done.
3. The recommendation doc's meta `campaign:` line must be right. Done: it now names
   `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b`. Evidence: the four config labels the doc cites exist only
   in that campaign's `results/`; none of the ten labels of the 2026-07-13-1657 campaign appears in the doc.
4. The hardest-tasks Recommended config sets the 35B at budget 16384. Done, with the speed ratios restated for that budget.
5. Articles live in `docs/articles/` for now: the full article `YYYY-MM-DD-<slug>.md`, the short post
   `linkedin/<same name>.md`, chart PNGs in `assets/`. The `CLAUDE.md` map says so.
6. Commit after the small fixes. Done on branch `restructure`.
7. Review the skeleton changes. Done: three independent reviews, each row checked against its source report. The
   review also found defects in the reports themselves, corrected the same day with dated markers:
   - the hardest-tasks report and the recommendation doc still printed the 35B's budget-4096 figures (worst-of-3 11,
     Δ −5.1) beside the new budget-16384 recommendation; at 16384 they are 19 and −0.8 (`MEASURED`, hardest-tasks
     Fluctuation table and Axis 2 row);
   - the 2026-10-31 preserved-thinking research doc said keep-newest at δ 0 was never run on our workload; one capped
     n=1 run exists (2026-10-31 redhat191-sharpsly2-w208-blind), and the errata pass had copied the stale sentence
     into the meta;
   - the MRCR report's conclusion 3 and meta still called the Gemma comparison clean;
   - the 2026-07-13 quality-tuning report printed its MiB peaks as "18.7/20.7 GiB" (18.3/20.2 GiB);
   - the 2026-10-30 dpf-brief-fix report's "~38 % decode" had no tag (it is the upper end of an `INFERRED` range).

## 3. Next steps, in order

### Step 1 — fix the four published articles (desk, new session)

- Input: the per-file edit list under "S3.0" in `series-s3-quality-at-depth.md`. It covers the four files in
  `docs/articles/` and their four short posts in `docs/articles/linkedin/`.
- Form, recommended and still to confirm: a dated correction note in three articles; archive
  `2026-07-16-reasoning-budget-and-how-we-know.md` as a duplicate of `2026-07-16-assumptions-vs-reality.md`.
- The short posts were already published on LinkedIn. Editing the repo copy does not change the post; decide per post
  whether to edit it on LinkedIn or add a comment there.
- After the edits: `python3 docs/catalog.py stale` → notes for the listed files → `merge` → `render` (articles are in the
  catalog; `reindex.py` does not scan them). Then tag the "published articles" entries in `CANDIDATES.md` §4.
- Worker: Opus `high`. The edits change published claims, and each one has to be checked against the source report.

### Step 2 — write the first articles (desk)

- Order: the table in §5 of the series analysis. The first seven are tier A: S1.1, S2.1, S1.2, S5.4, S6.2, S5.2, S3.1.
  S3.1 carries the corrections of step 1, so step 1 comes before it.
- Per article, the writer starts from its skeleton and works through its "Before writing" list. The skeletons were
  reviewed row by row against the source reports on 2026-11-23, but the reviewers sampled the rows the errata pass had
  not touched (at least one in three), so the writer still opens the source for every number an article prints.
- Rules for every article: §6.1 of the series analysis (provenance tag and source doc beside every number; engine build,
  model, quant, ctx and KV type stated; ≥4 depths and the exponent for any depth claim).
- Before S5.4 (C3): decide whether the short correctness check runs first (series analysis §7 item 2).
- Before S4.1: decide whether to publish a critical piece about a beta engine, and whether to tell the upstream project
  first (§7 item 6).
- Open: what a post links to while the repo is private (§7 item 4).

### Step 3 — measurements (GPU)

Order and parameters: §4.3 and §5 of the series analysis. Every campaign goes through `/benchmark-new-campaign` and
`/benchmark-results`; `stack/gpu/gpu_exclusive.sh` runs before any boot.

| night | run | unlocks |
|---|---|---|
| 1 | the `presence_penalty` 0 vs 0.01 confirm pair on b11448, then the existing `campaigns/perf/2026-11-13-1143-27b-arms-speed/run.sh` | S2.2, S4.3; strengthens S4.2, S5.1, S6.3 |
| 2 | the f16 vs q8_0 KV curve at five depths | S2.3 |
| later | the served-models TS-TDD run; needs the serving hook in `bench/quality/run_capture.sh` first (section 4) | S3.2, S6.3 |
| later | S2.4 (ROCm vs Vulkan, needs the ROCm `-fa on` fault test first), S5.1, S6.1, S7.3 | the remaining tier-C articles |

Two small reruns would close open conflicts the reports now carry: MTP draft acceptance at `presence_penalty` 0 vs 1.5
with more seeds (hardest-tasks report), and the 27B Sly DFlash2 decode at 10k with δ, ctx, temperature and the statistic
fixed (the 0900 and 1746 Radiance reports).

### Step 4 — desk items left open

| item | where | note |
|---|---|---|
| Per-stratum KLD re-score | `docs/findings/quality/2026-11-09-1825-27b-arms-kld.md` | precondition for the IQ4R vs Q4_K_XL ranking sentence in S7.2; no GPU, the data is committed |
| KLD 78/128 vs 77/87; IQ6R boot vs `--tp 2` | same report | no committed data settles them; do not quote |
| `2026-09-12-1055` Radiance evaluation | `docs/findings/radiance/` | eleven internal conflicts, not in the errata pass; articles quote its named rows only |
| "1.9–2.4× faster decode" | hipfire rocm713 report, L18 | not checked in the pass; verify before S4.1 or S4.2 quotes it |
| Sly version of the arms-speed campaign | `docs/articles/TOPIC-MAP.md` T07 says 1.9.1, the campaign `spec.json` pins 1.11.0-rocm10.1 | owner decides which is stale |
| "~7 min per agent switch" tagged `MEASURED` | `docs/articles/TOPIC-MAP.md` T10 | tag to check |
| C15 hook tags review quality `MEASURED` | `docs/articles/CANDIDATES.md` | blocks one S6.1 row |
| ROCm `-fa on` on `b11448-rocm`: crash or clean? | 2026-10-07 rocm-fa-hsa-memory-fault says it crashes on a free GPU; 2026-10-08 15:55 llamacpp-b11448-build-check says a standalone run with `-fa on` completed | found in the skeleton review; reconcile before S2.4 or S1.3 says it faults |
| 512-token decode on ROCm 10: 156.9 tok/s | only in the committed `results/rocm10-dflash-on-nosidecar.jsonl` of the hipfire campaign, in no report; llama.cpp was not re-measured beside it | S4.1 quotes the ROCm 7.13 pair only, with the SUPERSEDED note |
| 200K f16 load in 31 s | 2026-07-12 27b-maxctx-f16 banner tags it `MEASURED`; no committed row of the campaign holds a 200K config | S1.2 cites the banner |
| vllm-radiance 0.9.3 also ran with `VLLM_ROCM_USE_AITER=1` | `docs/research/vllm/2026-07-12-2300-rdna4-vllm-aiter-fp8-status.md` | found by the review, outside the listed erratum; owner's call |
| The four incidents that exist only as `CLAUDE.md` prose | needs a findings note under `docs/findings/` | unlocks S1.3 (tier D) |
| Stale operational files | findings file §5 (`versions.md`, `models.yaml`, `GUIDE.md`, one campaign README) | matter for S1.1 and S6.3 |

## 4. Improvement ideas

Recommendations only; none is implemented. Each names what it would have saved in this session or which article it
unblocks.

### 4.1 Tools that block an article

| tool | change | unblocks |
|---|---|---|
| `bench/quality/run_capture.sh` | a serving hook or base-URL mode; today it serves only through `serve_llamacpp.sh` | S3.2 (Radiance and Sly arms), and through it S6.3 |
| `bench/core/report.py` | a log-log chart with the fit, exponent and R² in the legend | S4.1, S4.2 (iron rule 16) |
| `bench/core/report.py` | a cold-vs-warm TTFT pair chart | S2.1 hero chart |
| `bench/perf/kld_probe.py`, `kld_charts.py` | long-prompt support and a KL-vs-depth chart | S7.3 |
| `bench/build-check/compare_builds.py` | refuse PROMOTE without the 32768 shape | S2.4 |

The full list of nine tool gaps is in §4 of the findings file.

### 4.2 Docs tooling

| tool | change | why |
|---|---|---|
| `docs/reindex.py` | add `--help` and a `--check` mode that writes nothing | it has no argument parsing: `reindex.py --help` rewrote `INDEX.md` in this session |
| `docs/catalog.py` | index H1 and `####` headings | the heading parser reads only `##` and `###`, which causes the 21 `where` warnings at every merge |
| `docs/catalog.py` | a `check` subcommand for note files | the validator used today is a script in the private, git-ignored `notes/tmp/`; it can be lost |
| `docs/catalog.py` | a "re-note from a diff" mode: split the stale docs into pieces and hand each piece the old notes plus the diff | done by hand today for 29 docs; it avoided re-reading the full reports |
| `docs/catalog.py render` | list the open-conflict markers per doc in `CATALOG-problems.md` | today the open list is a `grep` |

### 4.3 Process

- **Document the errata markers.** The pass used four: `CORRECTED`, `OPEN CONFLICT`, `SUPERSEDED`, `NOTE`, each with a
  date. One paragraph in `docs/guides/GUIDE.md` (or iron rule 5) makes `grep -rc 'OPEN CONFLICT' docs/` the standing
  open list. Today it returns four reports: the KLD report, the hardest-tasks report, and the 0900 and 1746 Radiance
  reports.
- **Keep the skeletons in step with the reports.** After any fix to a source report, grep its file name in
  `docs/analysis/` and update the rows that quote it. This session needed a separate worker pass for that.
- **Check units in meta takeaways.** One report, `CLAUDE.md` and one published article printed a MiB figure as GiB with
  the decimal point moved (25,400 MiB as "25.4 GiB"). A small lint that compares "N GiB" in a takeaway against the MiB cells of the
  same doc would catch the class. Low priority.
- **Commit the rows behind hand-made tables.** The hipfire final analysis tables and the workers campaigns have no
  `results.jsonl`, so no tool can chart them and no reviewer can recompute them (S4.1, S4.2, S6.2).

## 5. How to start the next session

- To fix the published articles: "Apply the S3.0 edit list in `docs/analysis/series-s3-quality-at-depth.md` to the four
  articles and their short posts; confirm the form (correction note or archive) with me first."
- To write an article: "Write S1.1 from its skeleton in `docs/analysis/series-s1-setup-and-method.md`, following §6.1 of
  the series analysis."
- To measure: "Run night 1 of §3 step 3 in `docs/analysis/2026-11-23-1340-article-plan-next-steps.md`."
