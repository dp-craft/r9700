<!-- post · S6.2 · no image until G10 -->

Handed seven reports at 117k tokens on one AMD R9700, a free local 35B-A3B put 32 of 35 facts on the exact cited line, zero fabricated.

When a script, test suite, or grep verifies the result, Ornith-1.5-35B-A3B on native Radiance 1.16.0 matches Haiku max with zero API tokens and 3.66× faster median completion across 15 matched pairs (38.7 s vs 141.5 s on the median document split, remote API latency included): JSON queries via jq or python3, code inventories, manifest splits with zero lost lines, mechanical edits, and unit tests.

Ask it for judgement, exhaustive lists, prose paths, or retyping, and failures stay silent: table-buried incidents skipped, footnotes dropped, reversed signs in conclusions, truncated paths, or thinking timeouts. Its effort setting does nothing; stripping tool bloat, adding a short task prompt only on data or code jobs, and batching one report per session decide the result.

Caveat: most arms are single runs (n=1) on synthetic or repo-report fixtures. On the six shared reports, blind verdicts tied claude-haiku-5-5 at 14 of 18, yet Haiku high wins on analysis and completeness with fewer critical errors, fewer missed caveats, and real conflict detection. Route script-checkable work locally; keep exhaustive lists, synthesis, and verdicts on Haiku high or under human review.

Setup: keptn/ornith-1.5-35b-a3b-w4a8 on native Radiance 1.16.0 (built-in multi-token prediction, fp8 KV, single R9700 GPU), Claude Code headless.

Full routing table, numbers, and flags: https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/

#LocalLLM #ROCm

---

**Image:** no image until G10 (F1 routing table: job, verdict as colour + symbol + word, evidence with n, source; split across two 4:5 phone pages — Use locally / Review or Avoid — of at most 8 rows each).

**Alt text:** Two-part routing decision table for Ornith-1.5-35B-A3B on native Radiance 1.16.0 versus remote claude-haiku-5-5 on one AMD R9700 (mostly single runs, n=1): script-verified work such as JSON queries, code inventories, manifest file splits, unit tests, and line-cited fact pulls (32 of 35 exact at 117k tokens, zero fabricated) routes locally; exhaustive lists, footnoted caveats, prose retyping, and unreviewed verdicts stay on Haiku or human review.
