# Hugging Face / GitHub Discussions Note — S6.2

Use only on directly relevant local-worker / Claude Code / Ornith 1.5 / Radiance threads. Lead with pinned versions, routing table, and caveats.

---

**Subject:** Pairing `keptn/ornith-1.5-35b-a3b-w4a8` (native Radiance 1.16.0, R9700 32 GB) with Claude Code vs `claude-haiku-5-5`: routing boundary and harness notes

### Pinned Setup
- **Local worker:** `keptn/ornith-1.5-35b-a3b-w4a8` (`19.74 GiB` `.rad`) on `stilldeadcode/radiance:1.16.0` (MTP `K=3`, fp8 KV, single AMD Radeon AI PRO R9700 32 GB)
- **Cloud comparator:** `claude-haiku-5-5` (`max` on 17 standalone tasks; `high`/`medium`/`low` on multi-report extraction)
- **Scope:** 67 finished standalone worker sessions + 9 multi-report runs (mostly `n=1`, temp `1.0`)

### Summary Findings
- **Safe local routing (script/test/grep verified):** JSON queries via `jq`/`python3` (`1.0` to `130.5k`, `17.3 s` vs Haiku `67.8 s`), code inventories (`1.0` to `35.8k`, `.995` at `87.5k`), manifest file splits (`0` lost lines in `6/6` runs to `54.5k`, `38.7 s` vs `141.5 s`), unit tests (`16/16` mutants), line-cited fact pulls (`32/35` exact across `117.3k` tokens, `0` fabricated). Median across 15 matched pairs: `3.66×` faster wall time (`31.5 min` / `0` API tokens vs Haiku `max` `66.4 min` / `1.72M` tokens, API latency included).
- **Keep on Haiku `high` or human review:** exhaustive lists (`16, 16, 21 of 21` log classes vs Haiku `21/21`), table-buried/footnoted caveats (`19/32` missed incidents; `0/3` footnoted exclusions vs `6/6`), cross-report conflicts (`0` listed vs `4/4`), prose retyping (`480.5 s` / timeouts vs `242.4 s`), and unattended verdicts (`3` critical errors across `6` deep notes).
- **Harness tips:** effort flags (`low`..`xhigh`) are inert on Ornith (`591` gen / `405` reasoning at temp `0`); strip unused MCP/tool schemas (`33.2k → 3.0k` tokens); append concise `dp` prompt on `data`/`code` only (never `read`); batch 1 report per session when conclusions matter (`10/12` vs `7/12`).

Full write-up, Appendix A–C tables, and raw JSONL ledgers: https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/ (repo: https://github.com/dp-craft/r9700).
