# Community note: S6.2 (version 3)

**Where it fits.**

- **Hugging Face:** the Community tab of `keptn/ornith-1.5-35b-a3b-w4a8`. The finding is specific to this checkpoint:
  how it behaves as a Claude Code helper, which jobs it handles, and that its chat template ignores the effort value.
  Paste from the rule below.
- **GitHub:** only the short headroom note at the end, as a discussion on the Radiance engine's repository, if it has
  one open for user reports. It is one observation with an inferred cause, so word it as a report, not as a bug.
- Not for vLLM, ROCm or llama.cpp: none of them is involved in these runs.

---

**Subject:** Ornith 1.5 W4A8 as a Claude Code helper on one Radeon AI PRO R9700: what it handled, what it missed, and the effort setting

**Environment**

- Card: AMD Radeon AI PRO R9700 (RDNA4, gfx1201), 32 GB, one card, self-purchased
- Engine: `stilldeadcode/radiance:1.16.0` (`sha256:b1017ce0e615…`), native
- Model: `keptn/ornith-1.5-35b-a3b-w4a8` at `cfed0f8f`; built-in draft head, 3 draft tokens, 50.0% accepted
- Serving: window 262,144 tokens, fp8 KV cache, thinking on, temperature 1.0, top_p 0.95, top_k 20, presence penalty 1.5
- Client: Claude Code 2.1.312, headless, at most 80 turns per session; the comparison is `claude-haiku-5-5` as a
  Claude Code subagent on the same brief and input
- Dates: 2026-11-04 to 2026-11-06

**What I measured** (one run per row unless stated; Haiku at its highest effort on the single tasks and at high
effort on the multi-report sessions)

| Sub-task | Ornith 1.5 | Haiku | Note |
|---|---|---|---|
| JSON questions, `jq` and `python3` allowed | score 1.0 up to 131k tokens of input; 17.3 s at 8k | 1.0; 67.8 s at 8k | checked by a scorer |
| Python code inventory | 0.995 at 88k; 10.0 s small | 1.0; 65.7 s small | checked by a scorer |
| Split a document through a manifest | 0 lost lines in 6 of 6 runs; 38.7 s at 6k | 141.5 s at 6k | a script moves the text |
| Facts with line citations, seven reports, 117k tokens | 32 of 35 on the exact line, none invented | every fact exact at four and six reports | line lookup |
| Incidents in six notes of that session | 13 listed, 19 missed | 24 listed, 8 and 9 missed (six reports) | Claude Opus, blind, two passes |
| Every error class in a 340k-token log | all 21 once, 16 of 21 twice (three runs) | all 21 (one run) | the task's scorer |

Over the 15 single tasks both models finished, the scores were level on 12, and the local sessions took 31.5 minutes
in total against 66.4 for Haiku. Haiku's time includes API latency and its highest effort setting, so that is my
wait, not engine speed.

**The effort setting is not read by this model.** One prompt at temperature 0: the default and `reasoning_effort`
none, minimal, high and xhigh each returned 71 prompt tokens, 591 generated tokens and 405 reasoning tokens (my
starter script mapped none and minimal to high at the time, so those two show the mapping). With `enable_thinking`
false: 73, 26 and 0. The chat template reads one switch, thinking on or off. I have not tested what thinking off does
to quality.

**What made sessions faster:** a shell with `jq` and `python3` plus a brief that says which tool computes the answer.
The same JSON questions over 8k tokens took 64.9 s without a shell and 17.3 s with both, at the same score;
generated tokens fell from 13,358 to 3,403. For moving text, a manifest (line ranges and target files) executed by a
script, instead of retyping: 480.5 s retyping a 6k document against 38.7 s through a manifest.

**A clean session.** As deployed, my agent sent 33,154 tokens before any work; these flags cut it to 3,026:

```bash
MAX_TURNS=80 CLAUDE_CODE_AUTO_COMPACT_WINDOW=220000 \
  local-agent.sh "$(cat brief.txt)" \
  --tools "Read,Grep,Glob,Write" --strict-mcp-config --setting-sources "" --disable-slash-commands
# and CLAUDE_CODE_DISABLE_CLAUDE_MDS=1 in the settings the wrapper passes on
```

`local-agent.sh` is my own wrapper and not in the repository: it starts a headless `claude -p` session against the
local server and passes the extra arguments on.

**Caveats**

- Most settings ran once at temperature 1.0; one brief repeated three times spread by 0.235 in score.
- My own reports and small synthetic coding tasks; nothing on real repository work.
- Haiku ran with its own prompt, tools and effort, and started each session with far more context.
- On verdicts the gap is not settled: on four shared reports 8 and 9 of 12 against Haiku's 12 and 11, but over all six
  reports the second grading pass scored both 14 of 18.

**Links:** the full write-up with the routing table, tool lists and every session:
https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/ · data:
https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-05-0320-ornith-usecases and
https://github.com/dp-craft/r9700/tree/main/campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku

---

**Optional GitHub note (Radiance), headroom:**

With the creator's single-card configuration and the default `--gpu-headroom-mib 96`, my R9700 had 113 MiB of VRAM
free at peak during a speed probe, and my browser and desktop shell crashed a few minutes later; I infer the link from
the timing only. I now boot with `--gpu-headroom-mib 2048` on a card that also drives the screen, and have not
measured its effect on speed or capacity. Radiance 1.16.0, `keptn/ornith-1.5-35b-a3b-w4a8`, `--max-model-len 262144`,
`--kv-cache-dtype fp8`, `--num-speculative-tokens 3`.
