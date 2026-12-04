# r/LocalLLaMA fact sheet: S6.2 (version 3). Data only, not a post

r/LocalLLaMA does not accept posts that are completely or mainly written by an LLM. Write the post yourself, in your
own words; use this file only to copy the tables and to check numbers. If you ask for a light grammar polish of your
own draft, say so in the post.

Canonical article: https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/

## 1. Paste-ready setup and tables

**Setup:** one self-purchased AMD Radeon AI PRO R9700 (32 GB, gfx1201) · Radiance 1.16.0 (`stilldeadcode/radiance:1.16.0`), native · `keptn/ornith-1.5-35b-a3b-w4a8` (35B mixture of experts, about 3B active) with its built-in draft head, 3 draft tokens · fp8 KV, window 262,144 · thinking on, temperature 1.0, top_p 0.95, top_k 20, presence penalty 1.5 · Claude Code 2.1.312, headless · compared with `claude-haiku-5-5` as a Claude Code subagent on the same brief and input · mostly one run per setting

**Single tasks with a scorer** (15 tasks both finished; one session per model; Haiku at its highest effort, API
latency included):

| Task | Local score | Haiku score | Local (s) | Haiku (s) |
|---|---:|---:|---:|---:|
| JSON questions, `jq`/`python3`, 8k tokens | 1.0 | 1.0 | 17.3 | 67.8 |
| Python code inventory, small | 1.0 | 1.0 | 10.0 | 65.7 |
| Split a document through a manifest, 6k | 1.0 | 1.0 | 38.7 | 141.5 |
| Write tests for given code | 1.0 | 1.0 | 40.5 | 515.2 |
| Every error class, 18k-token log | 0.897 | 1.0 | 61.1 | 325.5 |
| Every error class, 340k-token log | 0.798 | 1.0 | 137.8 | 186.6 |
| Bug reports by kind, severity and file, 33k | 0.579 | 0.706 | 759.2 | 949.9 |

All 15 pairs: scores level on 12; Haiku took longer on all 15, from 1.06 to 12.72 times as long, 3.66 on the middle
pair (38.7 against 141.5 s). Totals: 31.5 minutes local against 66.4 for Haiku. The ratios are computed from the
measured times.

**Multi-report reading** (largest session per model: seven reports, 117k tokens, local; six reports, Haiku at high
effort; Claude Opus graded blind in two passes):

| Measure | Local | Haiku |
|---|---|---|
| Facts on the exact cited line | 32 of 35, none invented | every fact exact at four and six reports |
| Verdicts, four shared reports | 8 and 9 of 12 | 12 and 11 of 12 |
| Full configuration, same four reports | 6 and 5 of 8 | 8 and 8 of 8 |
| Incidents in six notes | 13 listed, 19 missed | 24 listed, 8 and 9 missed |
| Conflicts between the reports | none listed | 4 listed, all valid |
| A footnoted exclusion (script check) | listed in 0 of 3 notes | listed in 6 of 6 notes |

**Engine speed** (cold prompts, 256 generated tokens, one request at a time, mean of 3, rates computed from request
times on the client): decode 219.8 tok/s at 10k context, 205.0 at 50k, 174.5 at 100k; time to first token 0.78 s at
10k and 18.5 s at 100k. Three depths only, no curve fitted.

## 2. Number inventory (with the condition to keep)

**The headline**
- 32 of 35 facts on the exact cited line, none invented: one local session, seven reports, 117k tokens. The other 3
  were composite values (a pair of numbers written as one).
- 19 of 32 incidents missed: six graded notes of that same session (the graders scored 6 of its 7 notes); 32 is 13
  listed plus 19 missed, a computed sum. If the graders counted planted test sentences as listed incidents, the real
  share missed is higher, not lower.
- Planted test sentences: 9 of 9 in that session, 20 of 21 across the three local multi-report sessions; context had
  grown to 185k.

**Checkable work**
- JSON score 1.0 up to 131k tokens of input; code inventory 0.995 at 88k; tests caught 16 of 16 deliberately broken
  versions; 0 lost lines in 6 of 6 manifest splits.
- Code from a specification is a draft: 34, 26 and 29 of 34 hidden tests in three runs; one parser looped forever.
- Large log: the local model listed every error class in 1 of 3 runs (16, 16 and 21 of 21).

**What made it faster**
- Same JSON questions, 8k tokens: 64.9 s without a shell (task-only brief), 17.3 s with `jq`/`python3` and a brief
  that names the tool; generated tokens 13,358 against 3,403. The three no-shell sessions took 48 to 89 s.
- Shell with the task-only brief: 37.6 s, 4,620 generated tokens, but that ran three sessions at a time, so the time
  includes waiting.
- Retyping a 6k document without a shell: 480.5 s and 69,235 generated tokens; through a manifest: 38.7 s and 6,358.
  Two more retyping runs were cut after 10 to 12 minutes.
- Reasoning was 82 to 88% of generated tokens in the multi-report sessions.
- A self-check brief took longer on 8 of the 11 tasks where it ran beside the plain brief.

**Settings**
- Effort probe, temperature 0: 591 generated tokens at every effort value on the kept probe; 26 with thinking off. The
  template reads thinking on or off only. Thinking off is untested for quality.
- My 285-token system prompt: 33% fewer generated tokens on data tasks, 15% fewer on code, 20% more on reading tasks
  (the per-kind split is from my manual, not a committed table).
- Clean session: 33,154 tokens before any work as deployed, 3,026 with the flags.
- One report per session for notes: 10 of 12 against 7 of 12 in one Haiku grading, 8 of 12 in a second; at the edge
  of grader noise.

**Capacity and memory**
- Each document leaves 7.4k to 9.2k tokens of reasoning in the session; compaction at about 185k with seven reports;
  about 100k tokens of source per session is an estimate.
- Three sessions in parallel: 254 tok/s in total against a mean of 174 for sessions run alone, 1.46 times (from the
  prompt tests, not the speed probe).
- On the speed probe the default headroom of 96 MiB left 113 MiB free at peak; the desktop crashed minutes later (cause inferred from timing).
- VRAM peaks 32,059 to 32,531 MiB of 32,624 across the 67 task sessions, GTT 127 to 300 MiB, no growth.

**Haiku's own traps** (multi-report job unless noted)
- Low effort: with six reports all 30 fact lines came back malformed.
- Highest effort: one four-file job spent 128,000 thinking tokens and wrote nothing, four times in a row (a separate
  extraction job).
- As a grader at high effort: the same verdict as Opus on 26 of 40 notes.

**Do not claim**
- A ranking or a "faster engine": the time comparison includes API latency and Haiku's highest effort.
- That the local model matches Haiku on judgement, or that it loses every verdict (over six reports the second pass
  tied at 14 of 18).
- Anything about price or energy: neither was measured (Haiku logged one token total per session, 1.72 million over
  the 15 pairs, no input/output split).
- Speed beyond 100k or as a curve; coding quality on real repositories; anything about Ornith 1.0.
- That thinking off is safe.
- That the prompt fix for the footnote works: the best of 14 combinations listed it in 2 of 3 runs, on one report.
- "About 3.9 times" or "4 times faster on the median task": the median ratio is 3.66.
- An OS release: the article names none for these runs; do not add one.

## 3. Subreddit checklist

- [ ] The post text is mine, written by me; no LLM-drafted paragraphs. If a tool polished my grammar, I say so.
- [ ] Affiliation stated: self-purchased card, no ties to AMD, Anthropic, the Radiance project or the model's
      publishers.
- [ ] Self-promotion within the 1-in-10 rule; I take part in the thread.
- [ ] Title is factual, no all-caps, no exclamation mark, no "X times faster" without both times.
- [ ] Every ratio has both absolute values beside it; one-run results are called single runs.
- [ ] The time comparison is described as my wait (API latency and highest effort included), not engine speed.
- [ ] One link to the canonical article; the repository link only if asked.
