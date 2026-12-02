# X (Twitter) Thread — S6.2

Every post verified ≤280 characters.

## Post 1 (248 chars)
Handed 7 reports at 117k tokens on one AMD R9700, a free local 35B-A3B (Ornith 1.5 on native Radiance) put 32 of 35 facts on the exact cited line, zero fabricated.

Across 15 matched tasks: 3.66× faster median completion than Haiku max, 0 API tokens.

## Post 2 (266 chars)
Where it is safe: anything a script, test suite, or grep can verify.
- JSON queries via jq/python3: 1.0 to 130.5k (17.3 s vs Haiku 67.8 s)
- Code inventories: 1.0 to 35.8k (.995 at 87.5k)
- Manifest file splits: 0 lost lines in 6/6 runs
- Unit tests: 16/16 mutants

## Post 3 (267 chars)
Where it fails silently (keep on Haiku high or human review):
- Exhaustive lists (16, 16, 21 of 21 log classes vs Haiku 21/21)
- Footnoted caveats (0/3 vs 6/6) & conflicts (0 vs 4/4)
- Prose retyping (480.5 s / timeouts vs 242.4 s)
- Unreviewed verdicts (3 critical errors)

## Post 4 (244 chars)
Mostly n=1 arms on synthetic/repo-report fixtures; Haiku wall times include API latency.

Full routing table, working --tools flags, dp prompt rules, and all 102 raw rows:
https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/

#LocalLLM
