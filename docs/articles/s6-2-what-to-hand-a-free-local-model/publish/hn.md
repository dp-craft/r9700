# Hacker News Submission Card — S6.2

- **Submission type:** Normal link submission (NEVER "Show HN" — Show HN is for runnable tools/demos, not articles).
- **URL:** `https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/`
- **Title (plain, factual, no exclamation marks or editorializing):**
  `What to hand a free local 35B-A3B worker, and what to keep on Claude Haiku`

## Optional Author Comment (post only if submitting directly)

We ran 67 finished standalone worker sessions and 9 multi-report extraction runs pairing Claude Code with a free local 35B-A3B (`keptn/ornith-1.5-35b-a3b-w4a8` on native `Radiance 1.16.0`, single self-purchased 32 GB AMD R9700) against remote `claude-haiku-5-5`.

The clean dividing line turned out to be checkability rather than model size: on tasks verified by a script, test suite, or grep (`jq`/`python3` JSON queries to 130.5k tokens, code inventories to 87.5k, manifest-driven file splits with 0/6 line loss, unit tests killing 16/16 mutants, and line-cited fact pulls), local Ornith matched Haiku max at 0 API tokens and 3.66× faster median completion across 15 matched pairs (API latency included). On exhaustive lists, table-buried or footnoted caveats, prose retyping, and unreviewed verdicts, failures were silent (0 fabricated numbers, yet 19/32 missed incidents, 0/3 footnoted exclusions, and 3 critical errors across 6 deep notes).

Main caveat: most arms are `n=1` at temperature 1.0 on synthetic and repo-report fixtures, and Ornith 1.5 has no end-to-end TypeScript coding-quality eval yet. All 102 raw rows, tool flags, and prompt rules are in the article and public repo (`dp-craft/r9700`).
