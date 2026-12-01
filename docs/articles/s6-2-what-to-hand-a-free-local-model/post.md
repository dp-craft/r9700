<!-- post · S6.2 · no image until G10 -->

Handed seven reports at 117k tokens on one AMD R9700, a free local 35B-A3B put 32 of 35 facts on the exact cited line, zero fabricated.

When a script, test suite, or grep can verify the result, Ornith-1.5-35B-A3B on native Radiance 1.16.0 matches Haiku max (on standalone tasks) with zero API token spend and 3.66× faster median completion across 15 matched pairs (38.7 s vs 141.5 s on the median small document split, remote API latency included): JSON queries via jq or python3, code inventories, manifest-driven file splits with zero lost lines, mechanical edits, and unit tests.

Ask it for judgement, exhaustive lists, prose path extraction, or document retyping, and the errors stay quiet: table-buried incidents skipped, footnoted exclusions dropped, occasional sign reversals in conclusions, truncated paths, or long thinking loops before a timeout. Its effort setting does nothing; stripping unused tool bloat, appending a short task-specific prompt only on data and code tasks, and batching one report per session when conclusions matter decide the result.

Caveat: most arms are single runs (n=1) on synthetic or repo-report fixtures. Ornith ran seven reports (117k) while blind grading covers the six shared reports, where 6-report blind verdicts tied claude-haiku-5-5 at 14 of 18, yet Haiku high still wins on analysis and completeness because it had fewer critical errors, missed far fewer caveats, and found cross-report conflicts. Route script-checkable work locally; keep exhaustive lists, synthesis, and final verdicts on Haiku high or under human review.

Setup: keptn/ornith-1.5-35b-a3b-w4a8 on native Radiance 1.16.0 (built-in multi-token prediction, fp8 KV cache, single R9700 GPU), Claude Code headless.

Full routing table, numbers, and launch flags: https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/

#LocalLLM #ROCm

---

**Image:** no image until G10 (F1 routing table: job, verdict as colour + symbol + word, evidence with n, source; split across two 4:5 phone pages — Use locally / Review or Avoid — of at most 8 rows each).

**Alt text:** Two-part routing decision table for Ornith-1.5-35B-A3B on native Radiance 1.16.0 versus remote claude-haiku-5-5 on one AMD R9700 (mostly single runs, n=1): script-verified work such as JSON queries, code inventories, manifest file splits, unit tests, and line-cited fact pulls (32 of 35 exact at 117k tokens, zero fabricated) routes locally; exhaustive lists, footnoted caveats, prose retyping, and unreviewed verdicts stay on Haiku or human review.
