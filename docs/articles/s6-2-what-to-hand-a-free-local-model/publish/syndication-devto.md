---
title: "What to hand a free local 35B-A3B worker, and what to keep on Claude Haiku"
published: false
description: "Across 67 finished use-case sessions and 9 multi-report extraction runs on one AMD R9700, Ornith-1.5-35B-A3B on native Radiance matched Haiku max on script-verified work (3.66× faster median completion, zero API tokens) but failed silently on exhaustive lists, footnoted caveats, prose retyping, and unreviewed verdicts."
tags: localllm, claudecode, rocm, amd
canonical_url: https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/
---

*Originally published at [https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/). Raw campaign rows and scripts: [dp-craft/r9700](https://github.com/dp-craft/r9700).*

**Handed seven reports at 117k tokens on one AMD R9700, a free local 35B-A3B (`Ornith 1.5` on native `Radiance 1.16.0`) put 32 of 35 facts on the exact cited line with zero fabrications. The boundary between safe local routing and cloud routing is checkability: route work a script, test suite, or grep can verify locally; keep exhaustive lists, footnoted caveats, prose retyping, and final verdicts on Claude Haiku `high` or human review.**

*Dajka Péter (dp-craft) · measurements taken 2026-11-04 to 2026-11-05*

> **Disclosure:** Self-purchased AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB); no affiliation with AMD, Anthropic, Radiance, or the model publishers. An LLM agent (Claude) drafted the text from committed benchmark reports; measurements, analysis decisions, editing, and conclusions are the author's. Most arms are single runs (`n=1`).

## Routing Summary

Across 15 matched standalone tasks where both models finished, remote `claude-haiku-5-5` (`max` effort) consumed **66.4 min** and **1.72M tokens** (`1,719,784`, `INFERRED` sum; `78.5 min` / `2.09M` across all 17 tasks), while local `Ornith 1.5` spent **31.5 min** (`1,887.8 s`, **0 API tokens**) with a **3.66× faster median completion** (`38.7 s` vs `141.5 s` on the median small document split, `INFERRED`, API latency included).

| Job Type | Verdict | Key Evidence (`MEASURED`, mostly `n=1`) |
|---|---|---|
| JSON queries via `jq`/`python3` | **Use locally** | `1.0` at S (`8.1k`), M (`40.5k`), L (`130.5k`); `17.3 s` vs Haiku `max` `67.8 s` (`3.92×`, `INFERRED`) |
| Code inventories | **Use locally** | `1.0` to `35.8k`, `.995` at `87.5k`; `10.0 s` vs `65.7 s` at S |
| Manifest-driven file splits (`V3`) | **Use locally** | `0` lost lines in `6 of 6` runs to `54.5k`; `38.7 s` vs `141.5 s` at S (`3.66×`, `INFERRED`) |
| Unit tests & mechanical edits | **Use locally** | Killed `16/16` mutants (`40.5 s` vs `515.2 s`); clean edits (`44.8 s` vs `174.4 s`) |
| Line-cited fact extraction | **Use locally** | `32/35` exact line-cited facts across 7 reports (`117.3k` tokens), `0` fabricated (`9/9` planted needles) |
| Deep conclusions / verdicts | **Review / Avoid unattended** | `8/12` & `9/12` vs Haiku `high` `12/12` & `11/12` on 4 deep reports (tied `14/18` on 6-report pass 2); `3` critical errors across `6` deep notes |
| Exhaustive lists, footnoted caveats, conflicts | **Avoid locally** | `340k` log classes: `16, 16, 21 of 21` vs Haiku `21/21`; `19` missed incidents of `32` vs Haiku `8–9`; footnoted exclusions `0/3` vs `6/6`; `0` listed conflicts vs `4/4` |
| Prose retyping / rewriting | **Avoid locally** | `6k` doc took `480.5 s` (`69,235` tokens) or timed out at `600–720 s`; Haiku `max` finished in `242.4 s` |

## Practical Harness Rules

1. **Ignore effort knobs on Ornith:** `low`/`medium`/`high`/`xhigh` produced identical token counts (`591` generated / `405` reasoning) at `temp 0`. Keep `enable_thinking: true` (thinking-off quality is untested).
2. **Strip tool bloat (`33.2k → 3.0k` tokens):** Drop unused MCP servers/Playwright tools (`25` tools = `20.8k` tokens) and pass profile-scoped `--tools` (`Read,Grep,Glob,Write` for `read`; add `Bash` for `data`; add `Edit,Bash` for `code`).
3. **Append the concise `dp` prompt on `data` and `code` only:** Never on `read` (it cost `+20%` tokens and `−.05` score on `12` read tasks).
4. **Watch Haiku's own effort traps:** `low` broke `30/30` structured `FACT` lines at `L`; `medium` traded incident recall for paths; `max` hung for `128,000` thinking tokens on a 4-file batch. Use Haiku **`high`** for analysis/completeness.

Read the full canonical report—including the `dp` prompt rules, context-budget formula (`~187k` compaction wall), `3`-session parallel throughput (`254 tok/s` aggregate, `~85 tok/s` per session), and full Appendix A–C tables—at **[https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/)**.

---

*© 2026 Dajka Péter (dp-craft). All rights reserved. Links and brief attributed quotes are permitted; reproducing, republishing, or commercial use without prior written permission is prohibited.*
