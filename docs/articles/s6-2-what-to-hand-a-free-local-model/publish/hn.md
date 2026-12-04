# Hacker News submission card: S6.2 (version 3)

- **Submission type:** a normal link submission. Never "Show HN": that is for things people can run or try, not for
  articles.
- **URL:** `https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/`
- **Title** (the article's own title is 81 characters, one over HN's 80; this drops its first word and changes
  nothing else, 76 characters, no editorializing):
  `Local model: 32 of 35 facts cited exactly, 19 of 32 recorded problems missed`

## Optional author comment (only if I submit it myself)

I wanted to know which Claude Code sub-tasks I can move from Claude Haiku to an open model on my own card: Ornith 1.5 (keptn/ornith-1.5-35b-a3b-w4a8, a 35B mixture-of-experts model with about 3B active) on the Radiance engine, one self-purchased AMD Radeon AI PRO R9700. Both ran as headless Claude Code sessions with the same written brief; on the single tasks a scorer written before the runs did the grading. Where a script, a test or a grep can check the result, the local model was level with Haiku on 12 of the 15 tasks both finished, and on every one of the 15 it finished sooner. Where nothing checks the answer, its notes left out caveats and conflicts without any sign in the output.

The biggest caveat: most settings ran once at temperature 1.0, on my own reports and small synthetic coding tasks, and Haiku's times include API latency at its highest effort setting, so they say what I wait for, not which engine is faster. Every session row, the scorers and the commands are in the public repo (https://github.com/dp-craft/r9700). If you have found a prompt or brief that makes a reasoning model list caveats that sit in footnotes, I would like to hear what worked.
