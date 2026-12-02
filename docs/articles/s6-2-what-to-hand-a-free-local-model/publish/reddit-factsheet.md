# r/LocalLLaMA Author Fact Sheet — S6.2 (Data Only — Do NOT Paste as Prose)

> **Policy reminder (`r/LocalLLaMA`):** Write your post in your own words and voice; use this file **only** as a verified table and number reference.

## 1. Paste-Ready Setup & Routing Table

**Setup:** Single self-purchased AMD Radeon AI PRO R9700 (32 GB), `stilldeadcode/radiance:1.16.0` serving `keptn/ornith-1.5-35b-a3b-w4a8` (MTP `K=3`, fp8 KV) wired into headless Claude Code vs remote `claude-haiku-5-5` (`max` on standalone tasks; `high`/`medium`/`low` on multi-report reading). Mostly `n=1`, temp `1.0`.

| Job | Route | Ornith 1.5 | Claude Haiku | Notes |
|---|---|---|---|---|
| JSON queries (`jq`/`python3`) | Local | `1.0` to `130.5k` (`17.3 s` @ S) | `1.0` @ S (`67.8 s`, `max`) | `3.92×` faster at S (`INFERRED`) |
| Code inventories | Local | `1.0` to `35.8k`, `.995` @ `87.5k` (`10.0 s` @ S) | `1.0` @ S (`65.7 s`, `max`) | Verified by script |
| Manifest file splits (`V3`) | Local | `0` lost lines (`6/6` runs to `54.5k`, `38.7 s` @ S) | `1.0` @ S (`141.5 s`, `max`) | Median 15-pair speedup: `3.66×` (`INFERRED`) |
| Unit tests (`testgen`) | Local | `16/16` mutants (`40.5 s`) | `16/16` (`515.2 s`, `max`) | — |
| Line-cited fact extraction | Local | `32/35` exact across `7` reports (`117.3k`), `0` fabricated | `30/30` @ L (`109.1k`, `high`) | `9/9` planted needles caught |
| Deep conclusions / verdicts | Review / Cloud | `8/12` & `9/12` on 4 deep reports (`14/18` tie on 6-report pass 2) | `12/12` & `11/12` (`high`) | `3` critical errors across `6` deep notes |
| Exhaustive lists & caveats | Cloud (`high`) | `16, 16, 21/21` log classes; `19/32` missed incidents; `0/3` footnoted exclusions | `21/21`; `8–9` missed; `6/6` exclusions | Silent relevance filtering |
| Prose retyping (`6k` doc) | Cloud | `480.5 s` (`69,235` tok) or timeout (`600–720 s`) | `242.4 s` (`max`) | Avoid local prose rewriting |

## 2. Verified Number Inventory (from `sources.md`)
- **15 matched standalone pairs:** Haiku `max` spent `66.4 min` and `1,719,784` (`1.72M`) tokens (`78.5 min` / `2,090,972` across all `17` tasks); local Ornith spent `31.5 min` (`1,887.8 s`) and `0` API tokens (`3.66×` median speedup, `INFERRED`, API latency included).
- **Why it happens (`INFERRED`):** `82–88%` of multi-doc tokens (up to `97.5%` on classification) are `<think>` tokens replayed across turns (`7.4–9.2k` tokens/doc). `jq`/`python3` offload cut JSON reasoning to `28.5–35.7%` (`3.8×` faster); manifest scripts cut `docsplit` generated tokens `69,235 → 6,358` (`12.4×` faster).
- **Throughput & concurrency:** Cold probe `219.8 / 205.0 / 174.5` tok/s decode at `10k / 50k / 100k` (`INFERRED` client-clock); `3` parallel sessions hit `254 tok/s` aggregate (`~85 tok/s` per session, `1.46×` over `174` serial mean).
- **Harness findings:** Effort knobs (`low`..`xhigh`) are ignored on Ornith (`591` gen / `405` reasoning at `temp 0`); stripping `48` extra tools cut prompt overhead `33.2k → 3.0k`; appending `dp` helped `data`/`code` but hurt `read` (`+20%` tokens, `−.05` score); single-doc batching lifted notes `7/12 → 10/12`.
- **Haiku effort traps:** `low` broke `30/30` `FACT` lines at L; `medium` traded incidents for paths; `max` hung for `128,000` thinking tokens on a 4-file batch.
- **Key caveats:** Mostly `n=1` at `temp 1.0`; Haiku wall times include API latency; no TypeScript coding-quality eval on Ornith 1.5 yet; `radiance:1.16.0` (not re-run on `2.3.0`); default `96 MiB` headroom crashed Chrome/GNOME.
- **Links:**
  - Canonical article: `https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/`
  - Public repo: `https://github.com/dp-craft/r9700`

## 3. Subreddit Compliance Checklist
- [ ] Prose written by you in your own voice (disclose polish only if used).
- [ ] State self-purchased R9700 / zero vendor affiliation.
- [ ] Keep self-promotion within the 1-in-10 community norm.
