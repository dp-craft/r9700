<!-- post · S6.2 -->
My free local model cited 32 of 35 facts on the exact line across seven reports, and missed most of the problems those reports record.

I wanted to know which Claude Code sub-tasks I can move from a paid helper, Claude Haiku, to an open 35B model on one Radeon AI PRO R9700. I expected size to decide. It did not.

What decides is whether a script, a test or a grep can check the result.

Questions over JSON, code inventories, tests, renames: the local model matched Haiku and usually finished sooner, with no API tokens. On facts with line citations it matched Haiku too, though Haiku was the faster one there.

Complete lists, caveats in footnotes and side notes, conflicts between reports, verdicts: it wrote clean notes that left things out, and one note reversed the sign of a result. Nothing in the output said so.

Two things I did not expect. The model's effort setting is connected to nothing. And what made it fast was not a cleverer brief alone: it was a shell with jq and python3, plus a brief that says which tool computes the answer.

The caveat: most of this is one run per setting on my own reports. So I trust the direction, not the decimals, and the article says where the gap closed on a second grading pass.

The routing rule, the figures and the commands: https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/

#LocalLLM #ClaudeCode

---

**Image:** `publish/img/M1-feed-1080x1350.png` (Figure 1, the routing rule: the Mermaid block rendered to `publish/img/M1.svg`, padded to 4:5 and rasterised with `bench/core/svg2png.py`, 2026-12-04).

**Alt text:** A decision path. A sub-task whose result a script, a test or a grep can check goes to the free local model, through a manifest if it would retype text, and the check is then run. A task nothing can check goes to Claude Haiku at high effort when it needs a complete list or a verdict, and otherwise to the local model, whose output I then read against the source.
