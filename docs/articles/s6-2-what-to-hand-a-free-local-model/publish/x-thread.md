# X thread: S6.2 (version 3)

Five posts, each at most 280 characters as X counts them (a link counts as 23). The article has no feed image (no `img/*-feed-*.png`); attach the routing rule to post 1 as a PNG rendered from `publish/img/M1.svg` (see the manual steps in the publish notes) or post it without an image. Optionally attach `img/F2-2x.png` (session time per task) to post 2. No hashtags, no thread emoji. Post them as one thread, replies in order.

## Post 1 (273 characters)

Which Claude Code sub-tasks can move from Claude Haiku to a free local model? I tested Ornith 1.5 on one AMD Radeon AI PRO R9700.

In one session over seven reports it cited 32 of 35 facts on the exact line, none invented. Its notes there missed 19 of 32 recorded problems.

Image (optional): the routing rule, rendered from `publish/img/M1.svg`. Alt text: the alt text of Figure 1 in `post.md`.

## Post 2 (253 characters)

What decides is not size. It is whether a script, a test or a grep can check the result.

On the 15 tasks both models finished, scores were level on 12. Time: 31.5 min local against 66.4 for Haiku, which ran at its highest effort with API time included.

Image (optional): `img/F2-2x.png`. Alt text: Fifteen tasks, each with the local model's session time and Haiku's; Haiku took longer on every one, from 1.06 to 12.72 times as long, and 3.66 times on the middle task, a document split at 38.7 against 141.5 seconds. Haiku's time includes API latency and its highest effort setting.

## Post 3 (262 characters)

The model's effort setting is connected to nothing: at temperature 0, every effort value gave the same 591 generated tokens.

What made it fast was a shell with jq and python3 plus a brief that names the tool. Same JSON questions, same score: 17 s instead of 65.

## Post 4 (257 characters)

Where nothing checks the answer, it fails quietly: clean notes that leave out caveats and conflicts.

Mostly one run per setting. On four reports its verdicts scored 8 and 9 of 12 against Haiku's 12 and 11; over all six, the second grading tied at 14 of 18.

## Post 5 (230 characters)

My rule now: checkable work goes local and the check runs after. Incident lists, footnoted caveats, conflicts and verdicts stay on Haiku at high effort.

The routing table, the tool lists and every session:
https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/
