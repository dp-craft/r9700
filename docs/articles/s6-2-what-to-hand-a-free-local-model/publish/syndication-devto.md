---
title: "Free local model: 32 of 35 facts cited exactly, 19 of 32 recorded problems missed"
published: false
description: "Which Claude Code sub-tasks can go to a free local model? On one AMD Radeon AI PRO R9700, Ornith 1.5 matched Claude Haiku where a script, a test or a grep can check the result, and missed things quietly where nothing could."
tags: localllm, claudecode, amd, llm
canonical_url: https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/
---

*Originally published at [https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/).*

**Both numbers come from one session over seven reports. What decides where a sub-task goes is whether a script, a test or a grep can check the result.**

*Peter Dajka · 2026-12-04 · independent, self-purchased hardware*

Claude Code hands small jobs to helper models: read these reports, query that log, write the tests. I pay for those helpers by the token, and a graphics card under my desk runs an open model for nothing. So I wanted to know which jobs I can move over.

I expected size to decide: small jobs local, big ones in the cloud. It did not. In one session over seven reports, my local model, Ornith 1.5, put 32 of 35 facts on the exact line it cited and invented none. In six of that session's seven notes it also missed 19 of the 32 incidents the graders counted, and one note reversed the sign of a result.

An incident here is a problem a report records about its own runs: a crash, an excluded measurement, a run that had to be redone.

What separates the two halves is not size. It is whether anything can check the answer. Most of what follows rests on one run per setting, so read the direction, not the decimals.

## The short version

- Hand the local model work whose result a script, a test or a grep can confirm: questions over JSON, code inventories, tests, mechanical edits, line-cited facts.
- On the 15 tasks both models finished, the local sessions took 31.5 minutes in total against 66.4 for Claude Haiku, and used no API tokens.
- Keep incident lists, footnoted caveats, cross-report conflicts and verdicts on Haiku: in the largest sessions the local verdicts on four reports scored 8 and 9 of 12, Haiku's 12 and 11.
- The failures are quiet. The output looks finished, and nothing in it tells you a caveat is missing.
- The model's effort setting does nothing. What made it faster was a shell with `jq` and `python3`, together with a brief that says which tool computes the answer.

![A decision path. A sub-task for a helper model: can a script, test or grep check the result? If yes and it would not retype text: the free local model, then run the check (JSON, inventories, tests, edits, cited facts); if it would retype text, ask for a manifest instead, then the same path. If nothing can check it: does it need a complete list or a verdict? If no: the local model, then read it against the source (summaries, notes on one document). If yes: Claude Haiku at high effort (incident lists, footnotes, conflicts, verdicts).](https://raw.githubusercontent.com/dp-craft/r9700/main/docs/articles/s6-2-what-to-hand-a-free-local-model/publish/img/M1.svg)

> **Figure 1.** The routing rule I use now. The first question decides almost everything; the boxes at the bottom name the kinds of task I measured on each path. On the left path the check is part of the job: the result counts only after the script or the tests have run.

The local model is Ornith 1.5, a 35-billion-parameter mixture-of-experts model of which about 3 billion parameters work on any one token (`keptn/ornith-1.5-35b-a3b-w4a8`). It runs on Radiance, a native inference engine for AMD cards, on one 32 GB Radeon AI PRO R9700. The cloud helper is Claude Haiku 5.5. Both were driven the same way, as headless Claude Code sessions with a written brief.

The work took three days. This is what ran:

| Round | Sessions | What it was for |
|---|---|---|
| Several reports in one session | 3 local, 6 Haiku | facts with line citations, notes and a synthesis; Claude Opus graded the notes blind for 2 local and all 6 Haiku sessions |
| Single tasks with a scorer | 67 local, 17 Haiku | 13 kinds of task, from questions over JSON to code written from a specification |
| Prompt tests | about 100 local | my own system prompt against Claude Code's: a first pass of 23 sessions, then a round of 79 with repeats |
| One missed footnote | 14 prompt and brief combinations | a caveat the local model would not list |

## Where a script can check the result, the local model matched Haiku, and on single tasks it finished sooner

I started with the jobs where a right answer can be verified by a machine. For each one I wrote a scorer first: a script that compares the output with a known answer, runs the tests, or counts lost lines.

Both models finished 15 tasks, one session per model on the same input. On 10 of them both got full marks, and on two more the scores were within 0.05 of each other, so they were level on 12 of 15 (every score: the appendix of the [full article](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/)).

On the other three Haiku scored higher, and each of those jobs asked for a complete list: every error class in an 18k-token log and in a 340k-token log, every file path in the larger set of bug reports.

Each of those three gaps is one run and smaller than the spread I saw between repeats of one brief. I count them because the repeats and a second input size point the same way: on the large log the local model listed every error class in only one of three runs. That weakness comes back below.

Size did little harm on the checkable jobs. The JSON score stayed at 1.0 all the way to 131k tokens of input, and the code inventory scored 0.995 at 88k. The tests it wrote caught all 16 deliberately broken versions of the code.

On time the local model was ahead on every one of the 15.

![Fifteen rows, one per task, each with a hollow dot for the local model's session time and a solid dot for Haiku's, sorted by how many times longer Haiku took. The ratio runs from 1.06 on grouping documents by type (178.3 seconds against 188.4) to 12.72 on writing tests (40.5 against 515.2). The middle row, splitting a document through a manifest, is 38.7 against 141.5 seconds, 3.66 times. In order between them: sorting sections into files 124.5 against 143.3; sorting 33k tokens of bug reports 759.2 against 949.9; error classes in a 340k-token log 137.8 against 186.6; sorting 9k tokens of bug reports 228.7 against 386.6; code from a spec 163.1 against 400.5; a summary of a 55k-token document 50.8 against 178.4; then after the middle row a rename across a repository 44.8 against 174.4; JSON questions with a script 17.3 against 67.8; error classes in an 18k-token log 61.1 against 325.5; a Python code inventory 10.0 against 65.7; a clear bug fix 14.3 against 109.9; a summary of a 6k-token document 18.7 against 149.5. Haiku took longer on every task.](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/img/F2-2x.png)

> **Figure 2.** One task per row, hollow dot the local model, solid dot Haiku, sorted by how many times longer Haiku took. Haiku's time includes the trip to the API and its highest effort setting, so read it as my wait, not as engine speed.

*Is that a fair race?*

Not quite. The API trip and the highest effort setting both sit on Haiku's side of every row, so the figure says what I wait for and pay for, not which engine is faster.

The result that surprised me most came from the first day. I gave the local model seven reports in one session, 117k tokens of text, and asked for facts with the line each one stands on. It put 32 of 35 on the exact line. The other three were composite values, a pair of numbers written as one, not misplaced numbers. It invented none.

It also found all 9 test sentences I had planted in the reports to check recall. By then the session's context had grown to 185k tokens.

Haiku at high effort matched this on the sessions it ran, with every fact on the exact line at four and at six reports. On this job it was also the faster one: the four-report session took Haiku 132 s and the local model 170 s, one run each.

## The time goes into reasoning, so give the model a tool and say which tool computes

The local model thinks before it answers, and it thinks a lot. In the multi-report sessions, 82 to 88% of the tokens it generated were reasoning. A slow session was almost never slow decoding. It was a long argument with itself.

So the fast session is the one where a tool does the exact work and the model only decides. I asked the same questions over the same 8k tokens of JSON in four sessions. The first three had no shell, so the model had to count by reasoning; they took 48 to 89 s. The fourth could run `jq` and `python3`, and its brief said to compute with them: 17 s, at the same score.

![Horizontal bars for four sessions that answered the same questions over 8k tokens of JSON, all with full marks. Three sessions had no shell. Their session times: 64.9 seconds with the task only, 48.0 with added rules, 88.6 with an added self-check. The fourth session could run jq and python3 and its brief said to compute with them: 17.3 seconds. Generated tokens, in thousands, in the same order: 13.4, 11.4, 18.6 and 3.4.](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/img/F3-2x.png)

> **Figure 3.** One JSON task, four sessions, one run each. Time follows the tokens the model generates: added rules took somewhat less and the self-check more, one run each; a shell with a brief that names the tool cost far less. The last row changes two things at once, so the figure cannot say which did the work; the table below can.

I first read that figure as a lesson about wording. That was wrong: the fourth session also has a different tool list. In a later round I gave the plain task-only brief a shell, and the model scripted the work by itself.

| Task and measure | No shell, task-only brief | Shell, task-only brief | Shell, brief names the method |
|---|---:|---:|---:|
| JSON questions, 8k tokens: time (s) | 64.9 | 37.6 | 17.3 |
| JSON questions: generated tokens | 13,358 | 4,620 | 3,403 |
| Document split, 6k tokens: time (s) | 480.5 | 86.1 | 38.7 |
| Document split: generated tokens | 69,235 | 13,588 | 6,358 |

The method in the last column is `jq` or `python3` for the JSON task and a manifest for the split. The middle column's sessions shared the card with two others, so their times include waiting.

The token counts do not, and they say the same: the shell removed most of the generated tokens, and naming the method removed a further part. With single runs, that split between the two effects is a direction, not a measurement.

The split rows are retyping at its worst. Without a shell the model copied the document out part by part, and the one clean run took 480 s. Two more retyping attempts were still running when I cut them after 10 to 12 minutes.

The best version changes the job. The model writes a manifest, a list of line ranges and target files, and a script moves the text. That is the 39 s run in the table, and a 55k-token document took 51 to 76 s the same way. No line was lost in any of the 6 manifest runs.

Asking the model to check itself usually cost time: on the 11 tasks where I ran a self-check brief beside the plain one, it took longer on 8. Added rules and self-checks rarely raised a score.

I measured one model, but I expect this to carry to other reasoning models behind an agent: give it the tool, say which tool computes, and let it decide while the tool copies and counts.

## Where nothing checks the answer, it missed things and did not say so

The other half of the first day's sessions was notes: for each report a conclusion, the configuration, and every incident the report records. Claude Opus graded the notes against the sources in two blind passes, without knowing which model wrote which.

The table compares the largest session each model ran: seven reports for the local model, six for Haiku at high effort, which did not run the seven. The first two rows are about four reports that both read.

| What I asked for | Local model | Haiku | Graded by |
|---|---|---|---|
| Verdicts on the four shared reports | 8 and 9 of 12 | 12 and 11 of 12 | Opus, two passes |
| Full configuration, same four reports | 6 and 5 of 8 | 8 and 8 of 8 | Opus, two passes |
| Incidents in six notes | 13 listed, 19 missed | 24 listed, 8 and 9 missed | Opus, two passes |
| Conflicts between the reports | none listed | 4 listed, all valid | Opus, two passes |
| One exclusion stated in two footnotes and the summary | listed in 0 of 3 notes | listed in 6 of 6 notes | a script that looks for the cited lines |
| Every error class in a 340k-token log | all 21 once, 16 of 21 twice | all 21, one run at highest effort | the task's scorer |

The third row is the headline number: 13 listed and 19 missed make the 32 incidents the graders counted. The footnote row counts notes on one report: the local model wrote three, one per session, and Haiku six, two at each of low, medium and high effort. The last row is from the single-task round.

The notes read well. That is the problem. The six graded notes of the largest local session carried three errors that would change a decision. One applied another model's speed to this one. One said a result ruled out a cause where the report called the evidence strong but not final.

The third reversed a sign: the report says the larger reasoning budget gained about 4.3 points, and the note said it lost them. Neither Opus pass caught that one. A later check by Haiku did.

I have to be careful with the verdict gap. On the four shared reports it is clear. Counting all six reports of the largest sessions, the second pass scored both models 14 of 18. So the local model does not lose every verdict. It loses on the hard ones, and I cannot tell in advance which those are.

*Can a better prompt fix the missed incidents?*

I tried. The test case was the exclusion in the table: a report comparing two builds says its first measurement ran cold, without a warm-up, and should be left out of the comparison. It says so in two footnotes and once in its summary.

I ran 14 combinations of system prompt and brief on that report: skeptical re-reading, a map of the source, a self-check, a rule to check every footnote. The best listed the exclusion in 2 of 3 runs, and it needed two things together: four rules of my own in place of Claude Code's prompt, and a brief that told it to check every footnote. Either one alone scored 0 of 3.

Every other combination scored 0 or 1, seven of them over a single run. Three runs on one report are a lead, not a result.

The model does read the whole file. My reading is that it judges those passages as not relevant. The plain test sentences I planted it found 20 of 21 times across the three multi-report sessions, so a planted recall test flatters every model: real incidents hide in tables and footnotes.

One job does not fit the rule cleanly. Code written from a specification can be checked by tests and is still only a draft: it passed 34, 26 and 29 of 34 hidden tests in three runs, and one parser it wrote looped forever. So I run the tests myself, with a timeout.

## The effort setting does nothing, and my own prompt helped only where a tool does the work

My first idea for the weak verdicts was the obvious one: make it think harder. Claude Code sends an effort level with each request, and I planned a run at the highest one.

It never happened, because the setting is not connected to anything. I sent the same prompt at temperature 0 with one effort value after another, an invalid one included, and the token counts were identical. On the probe I kept, every reply has exactly 591 generated tokens. The model's chat template reads one switch only, thinking on or off.

Thinking off does change something: 26 tokens instead of 591 on that probe. I have not tested what it does to quality, so I leave it on.

The second knob was my own system prompt, 285 tokens of working rules that I append to Claude Code's prompt. Here I got something wrong. After a round of repeats I made it the default for every kind of task, because pooled over all tasks it tied on score and generated 17% fewer tokens. My analysis by kind of task a day later said that was right for two kinds and wrong for the third.

| Kind of task | Generated tokens with my prompt | Score with my prompt | What I run now |
|---|---|---|---|
| Data: questions answered with `jq` or `python3` | 33% fewer | 0.02 higher, 9 tasks | my prompt added |
| Code: edits, tests, fixes | 15% fewer | no difference, 4 tasks | my prompt added |
| Reading: documents and logs | 20% more | 0.05 lower, 12 tasks | Claude Code's prompt alone |

By my own rule a gap under 0.05 between means is a tie, so the first two score differences are ties and the third sits exactly on the line. What decides is the generated tokens.

One cheaper change is measured on the wire: a clean session. As deployed, my local agent sent 33,154 tokens before any work: unused tool descriptions, project instructions, a skill list. A handful of flags cut that to 3,026. Every local session here ran clean, so I have no separate number for its effect on time or score.

A second change is not settled: one report per session for notes. One Haiku grading scored the conclusions 10 of 12 that way, against 7 of 12 with several reports in a session. A second grading of the same one-report notes gave 8 of 12, so the gap is at the edge of grader noise. I still do it, because a small session cannot run into compaction.

## One card decodes at about 220 tok/s for one session, and three sessions share it well

How fast is free? I measured the engine alone, with cold prompts at three context depths.

![Dot plot of nine requests of Ornith 1.5 on native Radiance 1.16.0 at 10k, 50k and 100k tokens of context, on an axis from 140 to 240 tokens per second. The means are 219.8, 205.0 and 174.5 tokens per second.](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/img/F4-2x.png)

> **Figure 4.** Decode speed of the local model, every request and the mean per depth; the axis starts at 140, not zero. The rates are computed from measured request times, and three depths are not enough to fit a curve.

Decode falls from about 220 tok/s at 10k tokens of context to about 175 at 100k. The wait before the first token grows much faster, from 0.78 s to 18.5 s for a cold prompt. In a real session most of the prompt is cached from the turn before, a pattern I did not measure here.

For batches I have a number from real agent sessions, not from this probe: in the prompt tests, three sessions in parallel produced 254 tok/s in total, against a mean of 174 for sessions that ran alone, 1.46 times the throughput. Each session is slower, so I do it for a queue of jobs, not for one urgent task.

Capacity is set by the reasoning again. Every document the model works through leaves 7.4k to 9.2k tokens of reasoning in the session. With seven reports, Claude Code compacted the context at about 185k, before the final synthesis. My estimate from that is to plan about 100k tokens of source per session.

> Side note: the loaded model fills the card. With the engine's defaults 113 MiB were free at peak, and my desktop crashed minutes after the speed test. If the card also drives your screen, see the flag under Configuration and commands below.

## Haiku has its own traps, and they sit in its effort setting

On Haiku the effort setting is real, and more is not always better. The first three rows are from the multi-report job, the last from a separate extraction job.

| Effort | What happened | What I use it for |
|---|---|---|
| low | fewest tokens; with six reports all 30 fact lines came back malformed | small jobs with no strict format |
| medium | best file-path recall, most incidents missed | pulling paths |
| high | most incidents listed and most valid conflicts; verdicts level with low | the default for notes, lists and synthesis |
| max | one four-file job spent 128,000 thinking tokens and wrote nothing, four times in a row | grading, or one file at a time |

Haiku is also a usable second reader, though not a referee: at high effort, grading the same 40 notes blind, it gave the same verdict as Opus on 26. So a flag from it is a reason to open the source, not a ruling.

## What to run

This holds for what I measured: Ornith 1.5 on Radiance on one R9700, Claude Code as the client, English reports and synthetic coding tasks, mostly one run per setting.

| Kind of sub-task | Where it goes | How I check it |
|---|---|---|
| Questions over JSON, code inventories, finding faults in a log | local: use | the script's own output; a count |
| Tests, renames, clear bug fixes | local: use | run the tests myself, with a timeout |
| Splitting or sorting documents | local: use, through a manifest | a script that counts lost lines |
| Facts with line citations | local: use | a script that looks up each cited line |
| Summaries, notes on one document | local: review | read the conclusion against the source |
| Code from a specification, bug triage | local: draft only | my own tests decide; paths with `grep` |
| Incident lists, footnoted caveats, conflicts, verdicts | Haiku at high effort | open the source for anything that decides |
| Every error class in a large log | Haiku; I measured it at the highest effort | open the source for anything that decides |
| Rewriting or retyping prose | avoid locally | |

A clean local session for reading tasks looks like this.

```bash
MAX_TURNS=80 CLAUDE_CODE_AUTO_COMPACT_WINDOW=220000 \
  local-agent.sh "$(cat brief.txt)" \
  --tools "Read,Grep,Glob,Write" --strict-mcp-config --setting-sources "" --disable-slash-commands
# and CLAUDE_CODE_DISABLE_CLAUDE_MDS=1 in the settings the wrapper passes on
```

`local-agent.sh` is my own wrapper and not in the repository: it starts a headless `claude -p` session against the local server and passes the extra arguments on, so the flags after the brief are Claude Code's own. The 220,000 compaction window is my repository's setting.

For data tasks add `Bash` to the tools and allow only `jq` and `python3`. For code tasks add `Edit` and `Bash` and allow the test runners. The three tool lists, the engine flags and the sampler are under Configuration and commands below.

Three rules I keep:

1. Give the session the tool, say in the brief which tool computes the answer, and ask for a manifest whenever text has to move.
2. Keep a session to about 100k tokens of source. One report per session for notes is my habit, not a proven gain.
3. Give fixed output fields and one real example line, and validate the format with a script.

## What I did not measure

- **Repeats.** Most settings ran once at temperature 1.0, and one brief repeated three times spread by 0.235 in score. A single-run gap smaller than that is not a finding, and on verdicts I count a gap under 4 of 18 as a tie.
- **Money.** I did not price it. Haiku's sessions are logged as one token total each, 1.72 million over the 15 pairs, without the split into input, cached and output tokens that a price needs. On the local side I have 31.5 minutes of card time and no energy figure for those sessions.
- **A matched setup.** Haiku ran with its own prompt, tools and effort, and started each session with far more context. The wall times include API latency, and one Haiku batch ran about five hours later.
- **Coding quality.** The coding tasks were small and written for this test. They say nothing about real repository work, and nothing here applies to the older Ornith 1.0.
- **Thinking switched off, or a reasoning budget.** Both exist and both are untested, so I cannot say thinking off is safe.
- **Depth beyond 100k, or a speed curve.** Three depths, cold prompts only.
- **Other languages, real repositories, the engine's newer release.** One Hungarian summary; everything else is English, on my own reports and on fixtures, and on the Radiance version named below.

## So, to sum up

1. **Route by checkability, not by size.** If a script, a test or a grep can confirm the result, the free model is the cheap and fast choice, at 8k tokens and at 131k.
2. **Give the model the tool and say which tool computes.** That is what made sessions faster. The effort setting bought nothing, because nothing reads it.
3. **I reserve the right to be wrong on the judgement gap.** It rests on a handful of reports and one run each, and with all six reports the second grading pass was a tie.

What is still missing for me: a coding-quality score for this model on real test-driven tasks. That comes later in this series.

## How I measured

| Part | What ran |
|---|---|
| GPU | AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`), 32 GB, 32,624 MiB reported, power cap 210 W on the first day (not logged on the second) |
| Host | Ryzen 5 3600, 31 GB RAM, kernel 7.0.0-38-generic, CPU governor `powersave` |
| Engine | `stilldeadcode/radiance:1.16.0` (`sha256:b1017ce0e615…`), native, no vLLM inside |
| Local model | `keptn/ornith-1.5-35b-a3b-w4a8` at `cfed0f8f`; built-in draft head with 3 draft tokens, 50.0% accepted |
| Serving | window 262,144 tokens, fp8 KV cache, thinking on, temperature 1.0, top_p 0.95, top_k 20, presence penalty 1.5 |
| Client | Claude Code 2.1.312, headless, at most 80 turns per session |
| Cloud helper | `claude-haiku-5-5` as Claude Code subagents; highest effort on the 17 task sessions, low, medium and high on the multi-report sessions |
| Graders | scripts with known answers for the task sessions; Claude Opus, blind, two passes, for the notes and syntheses of the multi-report sessions; Haiku, blind: at highest effort for the one-report notes, at high effort as a third grader on the 40 multi-report notes; a script that looks for the cited lines in the footnote case |
| Dates | 2026-11-04 to 2026-11-06 |

**Method.** Each task has a fixture with a known answer and a scorer written before the runs. A local session is one headless Claude Code run against the local server. A Haiku session is one subagent call on the same brief and fixture. Sessions that were cut or timed out are not results: four local sessions are excluded for that reason and named in the appendix of the [full article](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/). The two Haiku sessions paired with them are excluded from the 15-pair comparison.

**The multi-report sessions.** Four, six and seven of my own benchmark reports in one session (27k, 109k and 117k tokens), with fictional test sentences planted in copies of the reports. The six-report local session ran with a compaction window I set too low by mistake; I keep it as data on compaction and do not use it for capacity. The grading table compares the largest session each model ran: the seven-report session for the local model, of which the graders scored six notes, and the six-report session for Haiku, which did not run the seven. The grading files I kept do not say whether the graders counted planted test sentences among the incidents a note listed; if they did, the share of real incidents the local model missed is higher than 19 of 32, not lower.

**Provenance.** Every number is measured on this machine, or logged from the remote sessions, unless the text calls it derived, an estimate or inferred. Derived values are sums, ratios and shares computed from the measured rows: the 15-pair totals and ratios, the count of level pairs, the reasoning shares, the 32 incidents (13 listed plus 19 missed), the 8 of 11 self-check sessions, and the decode rates in Figure 4, which I compute from request times (the engine's own counters give 219.9, 205.4 and 175.2 tok/s). The session-size advice is an estimate.

**Memory.** Sampled VRAM peaked at 32,059 to 32,531 MiB of 32,624 across the 67 task sessions, with 127 to 300 MiB of shared system memory (GTT) and no growth, so nothing spilled. The prompt repeats, three sessions in parallel under my starter script, peaked at 29,239 to 29,914 MiB.

## Reproduce

The repository is [dp-craft/r9700](https://github.com/dp-craft/r9700). The campaigns are [`campaigns/workers/2026-11-05-0320-ornith-usecases`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases) (task sessions, Haiku sessions, prompt repeats, the footnote review) and [`campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku`](https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku) (multi-report sessions, blind grading, the effort probe). The speed probe is in [`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly). The reports behind this article are under `docs/findings/workers/` and `docs/findings/radiance/`.

The full article's appendix lists every session: all 15 pairs with both scores, the 67 finished local task sessions, the 17 Haiku sessions, the multi-report sessions and every request of the speed probe.

## Configuration and commands

Radiance 1.16.0, the model creator's single-card configuration, as used for the speed probe:

```bash
radiance --model /models/ornith-1.5-35b-a3b-w4a8.rad --host 127.0.0.1 --port 8000 \
  --tp 1 --max-num-seqs 8 --max-model-len 262144 --kv-cache-dtype fp8 \
  --num-speculative-tokens 3 --max-num-batched-tokens 2048 \
  --temp 1.0 --top-p 0.95 --top-k 20 --presence-penalty 1.5
```

The default `--gpu-headroom-mib` is 96. With it the card had 113 MiB free at peak on the speed probe, and my browser and desktop shell crashed a few minutes later; I infer the cause from the timing. To leave the desktop more room, raise it, for example `--gpu-headroom-mib 2048`; I have booted with that value and not measured its effect on speed or capacity. For three parallel sessions I start the server with `--max-num-seqs 3`.

Tool lists per kind of task, on top of `--permission-mode acceptEdits --strict-mcp-config --setting-sources "" --disable-slash-commands`:

```bash
# reading: documents, logs, summaries (Claude Code's prompt alone)
--tools "Read,Grep,Glob,Write" --allowedTools "Read,Grep,Glob,Write"
# data: JSON questions, manifests (my prompt appended)
--tools "Read,Grep,Glob,Write,Bash" --allowedTools "Read,Grep,Glob,Write,Bash(jq:*),Bash(python3:*)"
# code: edits, fixes, tests (my prompt appended)
--tools "Read,Grep,Glob,Write,Edit,Bash" \
--allowedTools "Read,Grep,Glob,Write,Edit,Bash(python3 -m pytest:*),Bash(pytest:*),Bash(npx vitest:*),Bash(npx tsc:*),Bash(git diff:*),Bash(git status:*),Bash(ls:*)"
```

`python3` on the data list can run anything, so use it only on material you trust. On the code list the model was denied 7 to 15 commands per session when writing code from a specification, mostly test-runner forms that are not on the list; run the tests yourself.

The effort probe I kept, one prompt at temperature 0: the default and `reasoning_effort` none, minimal, high and xhigh each returned 71 prompt tokens, 591 generated tokens and 405 reasoning tokens. By then my starter script mapped none and minimal to high, so those two lines show the mapping and nothing about the values themselves. The identical counts for low, medium, high, xhigh and an invalid value come from an earlier probe that my report describes and whose output I did not keep. With `enable_thinking` false: 73, 26 and 0.

## Glossary

- **Mixture of experts (MoE):** a model whose layers hold many expert sub-networks and route each token through a few of them, here about 3 billion of 35 billion parameters.
- **Draft head:** a small head inside the model that proposes the next few tokens, so the model checks several in one step.
- **Compaction:** Claude Code summarising a session's context when it nears a set size.
- **Manifest:** a list of line ranges and target files that the model writes and a script executes.
- **Incident:** a problem a report records about its own runs: a crash, a fault, an interrupted, discarded, excluded or redone measurement. The graders counted these against the source.
- **Planted test sentence:** a fictional sentence about such a problem that I added to a copy of a real report, to test recall against a known answer.
- **GTT:** system memory the GPU driver maps in addition to the card's own memory.

## Corrections

2026-12-03, before publication: my report of 2026-11-05 gives the median of the 15 time ratios as 3.9. Recomputed from the committed rows it is 3.66, the pair 38.7 s against 141.5 s, and this article uses the recomputed value. The same report made my system prompt the default for every kind of task after its repeats; my analysis by kind of task of 2026-11-06 limited it to data and code tasks, as described above.

## Disclosure

I bought the hardware myself and have no affiliation with AMD, Anthropic, the Radiance project or the model's publishers. The harnesses, scorers and conclusions are mine. An LLM agent (Claude) drafted this article from my committed reports and data; I edited it and I own the text.

---

*© 2026 Peter Dajka (dp-craft). All rights reserved. Links and brief attributed quotes are permitted; reproducing, republishing, or commercial use without prior written permission is prohibited.*
