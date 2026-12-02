# Notes — Article S4.0 (Dense 27B Engine Journey)

## Owner decisions applied

- **Byline:** `Dajka Péter (dp-craft) · draft of 2026-12-02 · measurements taken July–November 2026`
- **Metadata:** `version: 2`, `updated: 2026-12-02`, `published: none` after v2 human-first rewrite.
- **Byline:** `Peter Dajka · 2026-12-02 · independent, self-purchased hardware` (`Disclosure` in bottom `## Methodology, Hardware & Disclosures` names `Peter Dajka (dp-craft)`).

---

## Version 2 rewrite (`2026-12-02` — human-first essay pass)

Rewrote `article.md` (`version: 1` `4017` body / `1429` appendices → `version: 2` `2776` body / `1958` appendices) to lead with a crisp 3-paragraph human narrative and single 10-row Unified Evolution & Results Table using concrete model+quant identifiers, followed by four uniform `Stage 1`–`Stage 4` sections (`Goal → What happened & why → Uniform comparison table → Why we moved on / Takeaway → FIGURE F1–F4`) and bottom forensics (`Which Stack to Run Today`, `Limits & Open Questions`, `Methodology, Hardware & Disclosures`, `Corrections`, `Reproduce`, and `Appendix A–C`).

- **Body cleanliness & readability:** Removed all inline uppercase `MEASURED` / `INFERRED` / `CLAIMED` tags and raw commit/JSONL identifiers from narrative prose (kept plain-English `derived`, `fitted`, `n=1` qualifiers in body and moved granular forensics to Appendices A–B); removed backticks from ordinary counts, dates, and contexts; removed hardware-timeline wall, disclosure blockquote on screen 1, and redundant `Summary` / `Setup` / `Where it lost` recaps.
- **Ledger & post sync:** Added `200,000` (`llama.cpp b10909` `ctx 200,000`, verified in `docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md`) to `sources.md` row `35`; removed unprinted tokens `23` (row `12`), `8.1` (row `14`), `32,000` / `150,000` (row `15`), `15` / `19` footprint prose (row `16`), `29.8` / `25.5` (row `19`), `43` / `9` (row `20`), `2,061` / `2.0` / `1,771` / `1.7` (row `24`), `60` (row `28`), and `0.27.1` (row `50`); clarified `post.md` closing caveat (`MXFP4 KLD` settled tradeoff while `n=1` November checks await full depth sweeps; `214` words / `1,450` chars, 0 backticks, 3 hashtags, canonical URL).
- **Disclosure:** Self-purchased AMD Radeon AI PRO R9700; no affiliation with or material connection to AMD, `llama.cpp`, `hipfire`, `vLLM`, Sly, Radiance, or model publishers; independent harnesses, analysis, and writing; drafted with an LLM agent (Claude) from committed reports and edited/approved by the author (`Dajka Péter / dp-craft`).
- **Repository & URLs:** Public links directly to `https://github.com/dp-craft/r9700/...` committed findings and campaigns; canonical LinkedIn target `https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/`; unwritten series articles referenced as plain `"forthcoming"` text.

## Defaults and editorial policy

- **Section-level provenance default:** `Method` defines `MEASURED`, `INFERRED`, and `CLAIMED` in one sentence; the `Key milestone table`, `Results` subsections, and `Appendix A` carry a section-level `MEASURED` declaration, with every computed ratio, percentage delta, VRAM difference, and power-law extrapolation tagged `INFERRED` inline and every hardware/release-note specification tagged `CLAIMED`.
- **Strict scope & separation:**
  - `Qwen3.6-27B` (July `llama.cpp` `b9950` era) and `Qwen3.8-27B` (September–November era) are explicitly separated in the standfirst, summary, timeline box, milestone table, section headers, and Limits, with the `27.8 → 80.5` jump explicitly attributed to the model-generation upgrade plus speculative drafting and runtime changes rather than tuning alone.
  - `2026-11-27` `Sly 1.9.1 → 1.14.1` and `Radiance 1.17.0 → 2.3.0` smoke results are tagged `` `n=1` `` everywhere (never raw `<n=1>` HTML-tag syntax), placed under owner-capped clocks (`2350` MHz GFX / `875` MHz MEM), separated cleanly by `8K cold` vs `~10.5K cold conversation turn (turn 0)`, and omitted from comparative headlines (`standfirst` states only the settled KLD finding `7.1×–8.3×` while keeping `Radiance 2.3.0` `n >= 2` depth curves open).
  - `Sly 1.15.1` (wired into `stack/serve/vllm/start_redhat_27b.sh` on `2026-11-28`) is noted only as untested on `27B` (`stack/serve/vllm/UPGRADES.md`), and `Inkling-2-Mini` rows from the same November campaign directory are excluded as out of scope for dense `27B`.
- **Quarantined / voided rows excluded:**
  - Broken `ROCM_ATTN` decode rows (`2.8–2.9` tok/s) from host `vLLM 0.29.0` (`2026-09-11-2047`) are not quoted.
  - Voided early `64K`/`128K` `vitest`-corrupted scores (`24–33%`) from July are omitted in favor of the clean re-graded dataset (`2026-07-13-1657`).

## Revision log (`2026-12-02` — review round 1 applied)

Applied all 13 fact-checker issues (`FC #1–13`) and all delivered reader-reviewer issues (`RR #1–11`, plus `RR #12` disclosure below):

1. **Standfirst & KLD ratio (`FC #1`, `FC #11`, `RR #3`):** Removed `"MXFP4 doubles prefill speed over IQ4R-L-V4"` (`n=1` capped-clock prefill deltas are `+22.9%` and `+47.9%`, not `2×`); anchored `Qwen3.6 → Qwen3.8`, `AR` (`27.8`) + `MTP` (`55.2`) vs `DFlash2` (`80.5`), and settled `7.1×–8.3×` KLD (`0.056154 / 0.007944 = 7.07×`, `0.066219 / 0.007944 = 8.34×`) across `article.md`, `post.md`, `figures.md`, and `sources.md`.
2. **Kernarg proof attribution (`FC #2`, `RR #11`):** Attributed the `3/3` clean `HIP_FORCE_DEV_KERNARG=0` proof on `kernel 7.0.0-34-generic` exclusively to October 23 `Sly 1.6.0`; documented that late-October `1.8.1`/`1.9.1` ran on `kernel 7.0.0-38-generic` during `2026-10-24..11-17` without `HIP_FORCE_DEV_KERNARG=0` (`0` documented faults) before `sly-official` restored the flag defensively on `2026-11-17`.
3. **July `b9950` vs September `b10909` separation (`FC #3`, `RR #3`, `RR #9`):** Separated July `llama.cpp b9950` (`Qwen3.6-27B`: `756.3/27.8` `MTP=0` AR and `716.7/55.2` `MTP=1` at `32K`; `1,551–2,841` MiB GTT at `~132.9K`) from September `llama.cpp b10909` (`Qwen3.8-27B-UD-Q4_K_XL`, `q8_0` KV for `200K` fit on 32 GB, `67.40 → 35.43` across `8K–98K`), and updated `post.md` and `F3p` (`figures.md`) to match.
4. **`vllm-radiance 0.9.3` Phase B vs `2026-09-12-1055` (`FC #4`, `RR #5`):** Corrected Phase B KV precision to **`auto` (`BF16`)** (since Phase A falsified `fp8` KV capacity) and depths to **`8K / 20K / 40K / 98K`** (`50.56 vs 49.48` at `40K`); attributed warm 32K tails (`2.526/2.428` vs `3.341/3.357` s) and shallow `agentic-8000` (`+26%`) / `codereview-8000` (`+49%`) explicitly to the earlier `ctx 36,864` / `R4D+MTP8` evaluation (`2026-09-12-1055`).
5. **`hipfire` milestone row & `Sly 1.6.0` reconciliation (`FC #5`, `FC #6`, `RR #11`):** Fixed `hipfire` `73K` row (`146.7` / `11.4` both ran with `DFlash` active alongside AR `23.2`); explained `Sly 1.6.0` AR `p50` `exponent -0.206` (`R² 0.845`) includes JIT `rep 0` hits (`1,870`/`1,987`) unlike clean `rep 1` (`2,845 / 2,574 / 2,291 / 1,500`); reported 2-rep `DFlash2` prefill means (`2,645 / 2,640 / 2,356 / 1,499` with `8K` `rep 0/1` `2,502/2,788`); compared `131K` turn 8 (`15,084` new on `115,648` cached) to `90.22 s at 136K cold`; tightened fault summary to `"two of the three 1.6.0 campaigns"` (`150K AR` and `170K DFlash2`; `0` faults in `29` reqs on `150K DFlash2`).
6. **Templates, checkpoint names, generation counts, HTML tags, `INFERRED` tags (`FC #7–13`):** Fixed `froggeric-v22.5` / `v22.5-sly2` / `dp-sharp` / `sharp` & Cactus `δ 0.5 / δ 0 / δ 0.3`; replaced `Qwopus-27B-v3` with `Qwopus3.6-27B-v1-preview-Q4_K_M` and `UD-Q4_K_M` with `Q4_K_S` (`2026-07-10`); corrected generated token counts (`256` core sweeps, `512–2,048` dedicated probes); removed all bare `<n=1>`; tagged `+1,465 MiB`, `-11.8%`, `-19.1%`, `-2,381 MiB`, `-13.7%`, `-316 MiB` `INFERRED`; clarified `~92×` basis, host `settings-redhat.json` dependency, Oct (`262K`/`MAXSEQS=1`) vs Nov (`260K`/`MAXSEQS=2`) split, `RADIANCE_MXFP4_SANITIZE=0`, and complete `sources.md` ledger coverage.
7. **Stack & source verifications for reader fixes (`RR #1–11`):**
   - Verified `stack/serve/vllm/profiles/sly-official/_engine.env:34` (`RADIANCE_CACTUS_DELTA=${CACTUS_DELTA:-0}`) and `stack/serve/vllm/start_redhat_27b.sh:52` (`CACTUS_DELTA=0`): `CACTUS_DELTA=0` is the host wrapper variable, `RADIANCE_CACTUS_DELTA=0` is the container variable.
   - Verified `docs/findings/vllm/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth.md`: `-0.068` (`R² 0.895`) fits `DFlash2` verify steps/s (`27.15 → 22.53` steps/s), not `36.8 → 44.4` ms/step; replaced overloaded slope variable `k` with `exponent` across `article.md`, `figures.md`, and `sources.md`.
   - Verified `stack/serve/27b.conf` and `stack/serve/vllm/UPGRADES.md`: `262,000 → 260,000` (`MAXSEQS=2`) was adjusted on `2026-11-09`/`2026-11-10` for compaction headroom (`1.9.1` proven through `145K`, `1.14.1` `n=1` pending `100K+` `n=2` validation).
   - Added 4-line engine family tree + 64-layer hybrid `48+16` geometry note (`Setup`), split dense numeric paragraphs into scannable bullets, reported both prefill & decode on Nov `n=1` (`Radiance 2.3.0` `72.3` vs `Sly 1.14.1` `58.8` tok/s on `~10.5K` turn 0), replaced internal task labels (`W2-08 step A`, `nosidecar`, `rb1024`) with plain descriptions, defined every jargon term in Appendix C, and stripped backticks and `INFERRED`/`CLAIMED`/`<n=1>` noise from `post.md`.

## Condense log (`2026-12-02` — 2nd reader review applied)

- **Metadata kept:** `version: 1`, `updated: 2026-12-02`, `published: none`.
- **Headline/Summary/Post alignment:** Reframed consistently around **four chronological stages across six runtimes** (`llama.cpp`, `hipfire`, host `vLLM`, `vllm-radiance`, `Sly vLLM`, native `Radiance`) across two model generations (`Qwen3.6-27B` in July; `Qwen3.8-27B` in September–November).
- **Summary & section trims:** Converted the 320-word `## Summary` block into a 1-line opener plus four stage bullets; folded `## Where each engine lost or stalled` into five 1-line disqualifier bullets; tightened prose across `Why this journey matters`, `Setup`, `Method`, `Results`, `Why it happens`, `Limits`, `Scoped recommendation`, `Reproduce`, and `Corrections` while keeping Appendices A–C, all disclosures, exact env vars (`CACTUS_DELTA=0` / `RADIANCE_CACTUS_DELTA=0`, `HIP_FORCE_DEV_KERNARG=0`), and the three-way `Scoped recommendation` intact.
- **Explicit 2nd-review cuts & deduplication:**
  - Cut duplicate `2.25×` (`70.3` vs `31.1`) parenthetical and uncapped runaway token counts (`2,957`, `3,690`, `3,746`, `1,736`) from §1 (`2.25×` retained in `## Corrections`).
  - Cut unmatched `ROCm 10` `nosidecar` `156.9` aside, `164K` `hipfire`/`llama.cpp` out-of-range extrapolations (`476`, `88`, `28`, `2.2×`, `164K`) from §2/`Limits`/`F2`, and `~7 minutes` parenthetical.
  - Cut host `vLLM 0.29.0` `512+64` kernel-profiling breakdown (`963` kernels, `22.89` ms idle, `59.0` ms total, `21.85` ms GEMV, `~574` GB/s, `~19.5` µs).
  - Compressed `vllm-radiance 0.9.3` Phase A Mamba block padding (`3` groups, `1568/1600/1648`) and cut the earlier `ctx 36,864 / R4D+MTP8` (`2026-09-12-1055`) divergent-tail and shallow-workload detour (`36,864`, `2.526/2.428`, `44.312`, `3.341/3.357`, `38.167`, `+26%` `agentic-8000`, `+49%` `codereview-8000`, `ctx 220K`).
  - Cut `Sly 1.6.0` luck-probability arithmetic (`~8%`, `~3%`, `9/21` survival) while retaining `3/3` clean `Claude Code` + `1` `llama-swap` boot proof.
  - Moved exact July tokenized prompt lengths (`8,130–8,132`, `32,263–32,265`, `62,368–62,369`), `Sly 1.6.0` `rep 0` JIT numbers (`1,870`, `1,987`), `8K rep 0/1` (`2,502/2,788`), and build commit hashes (`961e4b26a`, `800ddf7`, `6fdd0ac`, `16a86728`) out of narrative prose into Appendices A–B only.
  - Deduplicated repeated `CACTUS_DELTA=0 (container RADIANCE_CACTUS_DELTA=0)` qualifiers: explained once in `Setup`, Appendix B, and Appendix C, using `CACTUS_DELTA=0` elsewhere.
- **Post & ledger sync:** Condensed `post.md` to four 1-point bullets (`214` words / `1445` chars / `29` distinct numbers before `---`, 3 hashtags, canonical URL near end, no backticks or `INFERRED` tags); synced `sources.md` (removed orphaned tokens/rows and updated meanings) and `figures.md` (`F2`/`F3`).
- **Word count & validator (`docs/articles.py check`):** Trimmed `article.md` body from `5756` to `4017` words (`appendices 1429`, `numbers checked 333`, `figures 4 gap`, `OWNER markers 0`, `DISPUTED 0`, `0 errors, 0 warnings`).

## Cut candidates

Applied in `2026-12-02` condense pass: previous candidates #1 (`vLLM 0.29.0` kernel profiling), #2 (July shallow token counts & duplicate `2.25×`), #3 (`vllm-radiance` Mamba block counts), #5 (`Sly 1.6.0` luck arithmetic), and #6 (`Where each engine lost or stalled` recap compression).

Remaining optional candidate (deferred intentionally — Appendices A–C kept in full):

1. **Appendix A full multi-row tables (`~370` words):** if a downstream host format favors shorter appendices, `Table A1`–`Table A3` can link directly to repository `results.jsonl` files while keeping the `Key milestone table` complete.
