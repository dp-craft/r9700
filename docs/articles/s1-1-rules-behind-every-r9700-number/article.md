<!-- article
id: S1.1
version: 1
updated: 2026-12-10
published: none
skeleton: docs/analysis/series-s1-setup-and-method.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# Eight rules for benchmarking local LLMs on one 32 GB AMD card, each left by a wrong number

**A speed figure is only usable with its build, its context depth, a memory sample and proof that the card was free. This is the setup behind every article on this site, and the incident behind each rule.**

*Peter Dajka · 2026-12-10 · independent, self-purchased hardware*

Every article on this site quotes speeds from one AMD Radeon AI PRO R9700 on my desk. Since July, several of my conclusions about that card have not survived a second look.

One memory figure was printed as a measurement although nothing had sampled it. One engine read prompts at about half llama.cpp's speed at 18K tokens of context and at less than a seventh of it at 73K. One refused boot was caused by a model that one of my own coding-agent sessions had loaded on the same card.

Each of those left a rule, and each rule is now a check that runs before, during or after a measurement. This page is what the other articles mean when they say "measured": the box, the software on it today, and the eight rules with the incident behind each. Several of the traps are about how engines report on themselves rather than about AMD, so they may apply to your own runs too.

## The short version

- **What a number needs:** its build and image, a curve over four or more context depths, a conversation that grows the way an agent's does, a memory sample taken during the run, and a card nobody else was using.
- **Why the depth:** llama.cpp read prompts about twice as fast as hipfire at 18K tokens and more than seven times as fast at 73K. A test at one depth would have hidden that.
- **Why the sample:** a July memory estimate used a per-token cache size four times too large, and its correction was printed as measured without a sample. Sampling later showed host memory in use in every configuration of a long coding test.
- **Why the free card:** a server from another session once made a window that fits look too big, and a quiet log and a status page that said ok have both covered for a slow or dead engine.
- **What the rules do not do:** they did not stop every later mistake. They make mistakes findable, and every correction is dated where it was made.

Prefill, KV cache, draft head, GTT and the other terms of the trade are explained in the Glossary at the end.

```mermaid
flowchart TD
  A["Card proven free"] --> B["Build and image pinned"]
  B --> C["Four or more depths"]
  C --> D["A conversation that grows"]
  D --> E["Memory sampled throughout"]
  E --> F["Faults and residency watched"]
  F --> G{"Run finished cleanly?"}
  G -->|"no"| H["Logged and set aside"]
  G -->|"yes"| I["Rows committed"]
  I --> J["Measured, derived or claimed"]
  J --> K["Article"]
```

> **Figure 1.** What a number passes on this card before it reaches an article. The eight checks are the sections below, in the same order, and each exists because a conclusion of mine once failed at that step.

## The box: one 32 GB card, and the software on it today

The card is an AMD Radeon AI PRO R9700: RDNA4 architecture, `gfx1201`, 32 GB of VRAM, which the driver reports as 32,624 MiB. It sits in a desktop with a Ryzen 5 3600 and 31 GB of RAM, and it also drives my screen.

So the desktop takes a slice of the card in every measurement. How big a slice, I have not published; what I have is the consequence. The speed probe of Ornith in my [article on the free local model](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/) peaked at 32,511 MiB with 113 MiB of the card free, and my version notes mark that configuration as not safe to run beside the desktop.

The card is shared with more than the desktop. I run coding-agent sessions on the same workstation, and they call the local models through llama-swap, a switcher that starts a llama-server whenever any client asks for a model.

Two of the incidents below are that: a server one of those sessions had started was holding memory while a measurement booted, and a campaign script launched from a session died when the session was closed. "Another session" in this article means one of my own agents.

One hardware fact shapes most results. The card's matrix units handle 8-bit floating point (FP8, the E4M3 format) but have no 4-bit instructions. The fastest setup in my [27B engine article](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/) runs 4-bit MXFP4 weights with 8-bit activations, so its matrix multiplies use the 8-bit units.

The software moves faster than the card. This is the state on the day I wrote this page, next to what the three other articles on this site ran on:

| Layer | Today | In the other articles | How I know |
|---|---|---|---|
| Operating system | Ubuntu 26.04.1 LTS, kernel 7.0.0-38-generic | kernel 7.0.0-38 in the October and November runs | queried today |
| ROCm, AMD's compute stack | 10.1.0, HIP 7.16, AMD clang 24 | ROCm 10.1 inside the vLLM images | queried today |
| Vulkan driver | Mesa RADV 26.2.6 | not printed | queried today |
| llama.cpp on Vulkan | b11448, Vulkan SDK 1.4.363.0 | b9950 in July, b10909 in September, b11448 in November | the promoted build link |
| llama.cpp on ROCm | a community-patched build, linked against ROCm 10.0 | a July build labelled b9950, the same label as one of the two in the naming story below, in the 27B article's dead end at about 8 tok/s; nothing since | the promoted build link |
| Sly vLLM image | 1.14.1-rocm10.1, reports vLLM 0.34.0 | 1.9.1-rocm10.1 | [the pinned image file](https://github.com/dp-craft/r9700/blob/main/stack/serve/images.conf) |
| Native Radiance | 2.3.0 | 1.16.0 | [the pinned image file](https://github.com/dp-craft/r9700/blob/main/stack/serve/images.conf) |
| Swap | a 4.7 GiB partition, active | none in the July reports; not recorded since | queried today |

Two rows need a word. The Radiance jump is more than a version: the 2.x line refuses the 8-bit float KV cache the free-local-model article ran on and uses an integer one, and it takes a YAML config where the old one took flags. A rerun of that article on today's pin is a different cache, and the pin is untested with Ornith 1.5.

The swap row is a gap of mine. My setup notes say to keep swap off for benchmark runs, the July reports record the box without it, and it was on when I checked today. The reports from September on do not record it, so I cannot say whether it was on during the October and November runs. It is one more thing the run metadata should carry.

Each of the two container-based engines has one pinned version for every model, and [the version matrix](https://github.com/dp-craft/r9700/blob/main/docs/guides/vllm/versions.md) lists which combination produced which measured numbers.

The models move as well. The current ones are Qwen3.8-27B, a dense model, served as 4-bit MXFP4 on vLLM and as a 4-bit GGUF file on llama.cpp; Qwen3.5-35B-A3B and Ornith-1.5-35B-A3B, two mixture-of-experts models; and Qwen3.6-35B-A3B on llama.cpp. Qwen3.6-27B and Qwen3.8-27B are different checkpoints, as are Ornith 1.0 and 1.5, and every article names the one it measured. Appendix B has the exact ids.

## A server from another session turned a window that fits into a refused boot, so every run first proves the card is free

In September I wanted to know how long a context window vLLM could give Qwen3.8-27B with its built-in draft head on and four sequences in parallel. vLLM answers that question at boot. It sizes its KV cache from the memory it finds after loading the weights, and if the cache cannot hold one full window, it refuses to start.

The first boot at a 114,688-token window refused. The cache got 4.35 GiB, room for 108,800 tokens, short of one window. That read like a finding: with the draft head on, this window does not fit. [My report on window budgets](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md) came close to saying so.

It was wrong because the card was not mine. A client in one of my agent sessions had asked llama-swap for a model, and the llama-server it started was holding memory.

Once it was gone, the same configuration on a clean card got 5.50 GiB for the cache and a pool of 138,416 tokens, and it booted. The rerun's own contention check was disabled by a bug in its script, so the clean card rests on my having looked, not on the sentinel. Two other configurations from the same batch showed the same depressed memory figure; they are marked suspect, and neither carries a conclusion on its own.

The mechanism is ordinary. An engine that sizes itself from free memory turns somebody else's process into a smaller cache, and a smaller cache into a refusal that looks like a property of the model. llama-swap loads a model whenever any client asks for one, so a card can be taken while a run is in progress.

The guard is a script that runs before every boot, [`gpu_exclusive.sh`](https://github.com/dp-craft/r9700/blob/main/stack/gpu/gpu_exclusive.sh). It asks llama-swap to unload its model, kills both processes of a hipfire server, waits up to a minute for the memory to come back, and refuses to continue if free VRAM is below a floor. When it refuses, it prints which process holds the card.

```bash
stack/gpu/gpu_exclusive.sh 26000   # floor in MiB; prints the free VRAM, or ABORT and the holding processes
```

The floor is the engine's known working set; the script's own default is 26,000 MiB.

Two details in it come from the engines. llama-swap's unload endpoint answers a GET request: a POST gets a 405, and a quiet `curl -sf` swallows that, so a cleanup step can report success and free nothing. The script prints the HTTP status instead. A hipfire server runs as two processes, a daemon and a server in front of it, and killing only the daemon leaves the server answering on the port.

The script has a limit, and the same report wrote it down: it proves the card free at the start, not throughout.

The campaign generator I use now adds two later checks. After each boot it compares the memory the engine holds with what it should hold, and after the depth ladder it measures one depth again and flags a drift past a tolerance. A second process that arrives in the middle of a run still has to show up in one of those.

## One build carried three version names, so the machine now reports its own build

In July I compared llama.cpp's ROCm and Vulkan builds on this card across three reports. Reading them again later, I found that one ROCm build directory on disk, `b9949-rocm`, is called `b1295` in [the first report](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-10-1810-rdna4-r9700-tuning-optimum.md) and `b9950` in the two that followed, [the sweep](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-11-1833-sweep-35b-rocm-vs-vulkan.md) and [the combination run](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-11-1844-campaign-combo35b.md). The first report even explained a prefill gap by a known regression in the build it named. Today I cannot tie that gap to a build with any confidence.

The second sign came the same week. In the context-limit run of the 27B model, the build field that llama.cpp reports about itself came back empty, so [that report](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md) names the build the campaign plan asked for, not one the server confirmed.

The third was quieter. In October, after ROCm 10.1 became the active stack, I checked what the llama.cpp ROCm binaries on disk actually load, against what the system says:

| Where the ROCm version is read | What it says |
|---|---|
| the installed stack, `/opt/rocm` | 10.1 |
| the promoted community-patched build, library path written at link time | 10.0 |
| the b10969 ROCm build, library path written at link time | 10.0 |
| what both binaries load at run time | 10.0 |

[The audit](https://github.com/dp-craft/r9700/blob/main/docs/findings/rocm-driver/2026-10-07-0749-rocm-10.1-vs-10.0-7.13.md) shows why. A binary's library search path (its RUNPATH) is written into it when it is linked, and both were linked in September, while 10.0 was active. Every measurement with those binaries since then is a ROCm 10.0 measurement, whatever the system reports. The promoted ROCm build is still linked that way, and the stack table above says so.

What I trusted each time was a label. A directory name, a release tag and the installed ROCm version are all written by people or scripts, and none of them is read from the binary that ran.

So the guard reads the running thing. My llama.cpp launcher saves the server's own `/props` and the full command line with every run; the vLLM launcher saves the image digest and the model revision.

The campaign generator refuses to start a measured cell until the weights are pinned by sha256 and the images by digest, and it writes the kernel, Mesa and ROCm versions into the run's metadata first. A new llama.cpp build is compared with the previous one by [a build check](https://github.com/dp-craft/r9700/tree/main/docs/findings/llamacpp/build-checks) before it is promoted. For a ROCm binary, two commands show what it will load:

```bash
readelf -d llama-server | grep RUNPATH          # written at link time
ldd llama-server | grep -E 'amdhip|rocblas'     # what it resolves today
```

## The gap between two engines grew almost fourfold with depth, so I measure curves

In September I tested hipfire, an engine with hand-written kernels for AMD cards, against llama.cpp on Vulkan: same card, same prompts, Qwen3.8-27B. On a short prompt with a long answer the two tied, within 1.3% on the whole request. Had I stopped there, hipfire would have looked like an equal.

Then came the depth curve, from [the hipfire report](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md):

| Prompt reading, tok/s | at 18K tokens | at 73K tokens | fitted exponent | fit quality, R² |
|---|---:|---:|---:|---:|
| llama.cpp, 16-bit KV cache | 901 | 594 | −0.294 | 0.992 |
| hipfire, default settings | 469 | 80.5 | −1.324 | 0.961 |

![Two lines of prompt-reading speed against conversation depth on log axes, 18K to 73K tokens. llama.cpp with a 16-bit KV cache runs from 901 tokens per second at 18K to 594 at 73K, drawn as a straight segment between its two printed depths. hipfire at its defaults starts at 469 at 18K, about half of llama.cpp, then falls to 260.5 at 37K, 108.7 at 55K and 80.5 at 73K, about a seventh of llama.cpp there.](img/F2.svg)

> **Figure 2.** The same two curves, as the report prints them. hipfire's line has all four measured depths; the report prints llama.cpp at two of its four, so that line is a straight segment, and the exponents in the table come from the report's fits over all four.

At 18K llama.cpp led by 1.9 times. At 73K it led by 7.4 times. Same card, same model, same prompts; only the depth moved. My [27B engine article](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/) draws these curves with two more variants, and it explains the hipfire part: its fast prompt kernel stops at 32,768 tokens, so the fall is really a step, and the exponent only summarises this range.

The values are medians of five runs, and the depth matters for the spread too. At 73K a repeat lands within about ±27%, against ±3% at the shallower depths, because only the 73K turn sustains load long enough for the card to throttle.

The same report found identical decode runs spread 1.9 times, 16.2 to 30.4 tok/s, with the card's power management as the cause. A single run at depth is not a number either.

Why does one depth mislead so badly? Prompt reading slows with depth roughly as a power law, rate ≈ a × depth^k, with a different exponent k per engine and per KV cache type. The ratio of two such curves then changes with depth as depth raised to the difference of their exponents. Here that difference is about one, so the gap grows roughly in step with the depth.

The rule I wrote from this draws the line at 36K: a comparison taken at or below it understates a long-context gap of this kind. The figure is the rule's, not a measured crossover; the measured points are 18K and 73K.

Where two curves cross, a shallow test picks the wrong engine outright. The same article shows that case: the first vLLM build lost decode to llama.cpp at 8K and was level by about 40K. [At about 98K](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md) it decoded about 25% faster. A test at 8K would have sent long agent sessions to the slower engine. The two setups also differed in KV cache type and window, so this shows the ranking flipping, not why.

My report also projected both curves to 164K. Those values are derived from a fit over 18K to 73K and are labelled that way. A power law taken 2.2 times past its last point is an assumption, not a measurement.

What I run now: no engine comparison from one depth. A campaign takes at least four depths with repeats, fits log rate against log depth, and prints the exponent and R² beside the rates. The exponent is the headline and the four points are the evidence; where the curve is a step, as hipfire's is, the points say so and the exponent does not.

The generator refuses a depth ladder shorter than four, and the figure tool refuses a fit over fewer than four points. A spec looks like this:

```json
"ladder": {"depths": [8000, 32000, 100000, 200000], "reps": 3}
```

## A cache that kept one conversation failed for two agents, so I measure conversations that grow

hipfire has a setting called `memory.prompt_cache_capacity`. I read it as a shared prefix cache, the kind that lets an agent re-send a long system prompt and history cheaply. [It is not](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md). It caches the token ids of the model's own replies. Reuse of the KV cache is a separate mechanism that keeps exactly one conversation and reuses the longest common prefix with it.

For one conversation that cache works, and the report checked it with the engine's own cache tracer. An appended turn reused all but 15 of its 15,611 tokens. It cost under 3 s, where a cold turn cost 33 to 35 s.

A cold one-shot probe cannot see any of that, and a single growing conversation only proves that some cache exists. What found the failure was two agents taking turns, sharing a 4.4K-token system prompt, each with its own 18K-token history. That two-agent probe is still the hand-built part of my method; the growing conversation below is the part every campaign runs.

Agent A's second message added 400 characters and took 52.4 s, about as long as its cold first turn of 53.4 s. With a second conversation in flight, the cache saved nothing. My report estimated about seven minutes per agent switch at 73K.

That is the shape agents really have. They do not send one big cold prompt. They load one to twenty thousand tokens, get an answer, add the next file and the reasoning, and repeat until the conversation is past 200K, with every earlier turn cached. For that pattern, cache reuse decides the wait more than raw prompt speed does:

| Engine, prompt of about 32K tokens | cold, s | prefix cached, s | ratio |
|---|---:|---:|---:|
| llama.cpp, July, Qwen3.6-27B | 42.7 | 3.1 | 13.7× |
| vllm-radiance, September, Qwen3.8-27B | 43.9 | 2.5 | 17.4× |

The two rows ran different models and prompts, so they are not a ranking of engines. The [serving-substrate report](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md) and the [vllm-radiance evaluation](https://github.com/dp-craft/r9700/blob/main/docs/findings/radiance/2026-09-12-1055-vllm-radiance-r9700-evaluation.md) hold the details.

The probe I now run grows a conversation the way an agent does, about 15K new tokens per turn. On the October Sly image with Qwen3.8-27B, its ninth turn, at 131K tokens with 115,280 of them cached, waited 14.3 s for its first token.

A cold prompt of 135.7K tokens on the same server waited 90.5 s, 6.3 times as long. Both figures are means of two requests, and in each pair the two requests landed within a second of each other.

![Two horizontal bars for one context size of about 131K to 136K tokens. A cold prompt of 135,691 tokens with nothing cached waited 90.5 seconds for its first token, the mean of two requests. The ninth turn of a growing conversation, at 131,017 tokens of which 115,280 were cached, waited 14.3 seconds, also the mean of two. The cold prompt waited 6.3 times as long.](img/F3.svg)

> **Figure 3.** Same server, about the same context size, two request shapes. The cold bar is what a one-shot depth probe reports; the conversation bar is what an agent at that depth waits.

The difference is the work. A cached turn reads only its new tokens, here about 16K, and attends over the cached ones; a cold prompt reads all 135.7K. A benchmark that only sends cold prompts measures a request an agent never makes.

The guard is the conversation mode of my prober, which every multi-engine campaign now runs after its depth ladder:

```bash
python3 bench/core/capture_engine.py conversation --url http://127.0.0.1:8000/v1 \
  --prompt-file codereview-150000.txt --start-tokens 10000 --step-tokens 15000 \
  --max-depth 145000 --max-tokens 256 --reps 2 --label conv > conv.jsonl
```

Each rep starts a fresh conversation with a unique first turn, so a rep never hits the previous one's cache. The two-agent test that exposed hipfire is not a cell the generator emits; the October report lists it among the things not measured.

## The memory arithmetic was four times off, so memory is sampled

In July I asked how deep Qwen3.6-27B could go on this card. I computed its KV cache from the model's dimensions as if every one of its blocks kept a cache: 260 KiB per token at 16 bits. That put the ceiling at 64K tokens with a 16-bit cache and 120K with an 8-bit one, and the run seemed to agree, because those were the largest windows that loaded.

[The report](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md) was corrected the same day. Qwen3.6-27B is a hybrid: only 16 of its 65 blocks are full attention. The rest are linear-attention blocks with a fixed-size state that does not grow with the context.

Only the 16 keep a cache per token, which comes to 64 KiB per token, a quarter of my assumption. By the same arithmetic the 16-bit limit moves to about 240K tokens; 64K and 120K were only the largest windows the run had tried.

The second mistake sat inside the correction. It said that a 200K window with a 16-bit cache loaded in 31 s with 29.0 GiB of VRAM, all under the measured label. The load time was measured. The 29.0 GiB was not: no memory sample was taken in any part of that run. It stood until a review in November marked it as unsampled.

The mechanism behind both: the per-token cache size depends on details a formula has to know, such as which layers keep a cache, how many heads they have and which cache type runs. The real footprint then adds compute buffers, driver staging memory and whatever else uses the card, my desktop included. A calculator can get the cache right and still get the card wrong.

What a sample shows instead came two days later. In a coding test at about 133K tokens of context, I ran 14 configurations of two models and sampled memory throughout. [The report](https://github.com/dp-craft/r9700/blob/main/docs/findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md) found host memory in use in every one of them.

![Paired horizontal bars for six configurations. Peak VRAM, against the card's 31.9 GiB: 27B Q4_K_M with 16-bit KV 29.1 GiB; 27B UD-Q4_K_XL 16-bit 29.8; 27B Q5_K_M 16-bit 30.7; 27B Q5_K_M 8-bit KV 26.8; 27B Q6_K 8-bit 29.5; 35B-A3B UD-Q4_K_M 16-bit 26.4. Peak host memory (GTT): 1.8, 1.9, 2.8, 1.7, 1.7 and 1.5 GiB. Even the 35B, with the lowest VRAM peak, used 1.5 GiB of host memory.](img/F4.svg)

> **Figure 4.** Sampled peaks of one boot per configuration, six of the 14, as the campaign digest prints them; five of the six had an earlier boot that peaked higher, by 0.7 GiB at most, and still below the card total. Every one used host memory through the GPU's shared-memory window (GTT) anyway.

The amounts were 1.5 to 2.8 GiB, and the lightest configuration, the 35B mixture-of-experts model with about 5 GiB of VRAM to spare, used them too. So it is not simply a full card, and the cause is still open.

Why the report calls that a risk: the July box ran without swap, so host memory the GPU pins is memory the rest of the machine cannot page out. If the use grows during a long unattended run, the report's word for the outcome is a freeze, and it says so for every configuration in it.

The same samples settled a question the arithmetic had left open. The 27B at Q5_K_M with a 16-bit cache and the larger thinking budget, a configuration not drawn above, loaded the full 163,840-token window and completed its tasks at about 98% of the card, with 2.8 GiB in host memory as well. It fits, and it has no margin.

The sampler runs beside every boot now, and a report without a memory column is incomplete. The hybrid-aware calculator still exists, as a pre-flight check that skips a configuration that cannot fit; its number never appears in a report as usage.

```bash
python3 stack/gpu/vram_sampler.py --out gpu_samples.csv --interval 1 &   # VRAM, GTT, power, clocks
python3 bench/core/gguf_kv.py model.gguf --weights-gib 15.0              # a planning bound, never a result
```

## A quiet log and a healthy status page hid a slow engine and a dead one

Two of these came from hipfire in September, and one from the Sly image in October.

hipfire keeps its KV cache in virtual memory and pages it in on demand. When another process holds VRAM, hipfire does not fail. It gets slower, and nothing appears in any log. One early result had to be discarded because llama-swap still held 30,343 MiB of the card's 32,624 while hipfire was loading. Nothing in the run itself had said so.

llama.cpp would have failed loudly in the same spot. It reserves its whole KV window at load, so a shared card turns into a load error nobody can miss. Whether a clean log means a clean run depends on how the engine allocates memory.

The second case was worse. On 7 of 19 boots without its draft model, hipfire hit a GPU memory fault on the first large request. The daemon did not exit. Ten minutes later its health endpoint still answered `{"status":"ok"}`, while the request hung until the process was killed.

The endpoint never touches the GPU. Any supervisor that uses it as a liveness check, llama-swap's default included, keeps sending requests to a dead engine. My [27B engine article](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/) tells the October case on the Sly image, a fault traced to one cleared address bit, with a health endpoint that also kept answering.

| Signal | What it said | What was happening |
|---|---|---|
| hipfire log, card shared | nothing | paging, slower, the result invalid |
| hipfire health endpoint | ok | engine stuck after a GPU fault |
| Sly health endpoint, October | answering | engine dead after a GPU fault |

So I check what the engine holds and what its log says while it runs. After each boot, the campaign generator compares the memory the engine holds, from `amd-smi process -g 0`, with its expected working set, and stamps every row of that boot `ok`, `low` or `unknown`. During every cell, a watcher reads the server log for `Memory Fault` and aborts the run on sight; the cell's rows go to a quarantine file instead of the results.

## An aborted boot is logged and set aside, never counted

In October I started a campaign on Sly vLLM 1.6.0 with a 4-bit MXFP4 checkpoint of Qwen3.8-27B and a drafter. Seven minutes in, during the engine's kernel warm-up, the server stopped. Its log had no error, no watchdog fired, and the failure list stayed empty.

It mattered because I was counting GPU memory faults on that image at the time: the same symptom as the hipfire case above, an engine hung after a memory fault with its health endpoint answering. A stopped boot could easily have gone into the count as one more.

[The report](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md) found the cause. The agent session that had launched the campaign was being closed, and closing it killed the campaign script. The script's exit trap, written to clean up after itself, then ran the server's stop command. The run had been tied to the life of a session that was ending.

The boot served no requests, so it was not counted as a faulted boot. Its log is kept under its own name, and the campaign was relaunched detached from any session and resumed from its markers. The tally across my two campaigns and a smoke boot on that image reads one fault in 57 requests over three serving boots, and the stopped boot is not in it.

The guard is in how rows get written. My prober writes a probe's rows once, when it has finished. The campaign script keeps a marker per finished cell, so a rerun resumes instead of mixing. A cell whose replies come back shorter than a set minimum writes no rows and is reported as incomplete, and a GPU fault moves a cell's rows into quarantine.

| Run | What happened | What I did |
|---|---|---|
| Sly boot, October | stopped when the session that launched it closed | log kept, not counted, relaunched detached |
| vLLM boot at a 114,688-token window, September | measured on a shared card | quarantined, measured again on a clean card |
| four local agent sessions, November | cut or timed out | excluded and named in the article's appendix |

The last row is from my [article on the free local model](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/), whose comparison leaves out the four cut sessions and the two cloud sessions paired with them.

## A guess was written as a cause, so every number says where it came from

In July I tuned Qwen3.6-27B's sampling and thinking budget on hard agentic tasks. Three configurations had unlimited thinking and the draft head on, and differed only in two draft settings, `--spec-draft-p-min` and `--spec-draft-n-max`. Each of them had a runaway: one of 14 tasks thought until the 8,192-token cap and never answered. Every configuration with a capped budget had none.

The first draft of [the report](https://github.com/dp-craft/r9700/blob/main/docs/findings/quality/2026-07-13-1138-27b-quality-tuning.md) explained it. Tuning the draft acceptance, it said, encourages longer speculative trajectories that spiral. It read like a finding. It was a guess that nobody had measured, written down as the cause.

Three days later [a targeted run](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-16-0927-mtp-sampler-tax.md) showed that both draft settings are live, but what they change is how many tokens the draft proposes per step, which shows up as speed. They have no path to how long the model reasons. The report was corrected in place that day: the fix is the cap.

A review in November narrowed it once more. Every configuration in that test was a single run, so an uncapped budget and an uncapped budget with the draft head on cannot be told apart. The one observation that points at the budget alone, an uncapped configuration with the draft head off that had no runaway, is itself one run, so the question stays open.

Why did it look like a pattern? The draft settings did change which single reply each random seed produced, so three configurations gave three different draws of one run each. Without repeated runs, a reshuffle looks like an effect.

What I do about it is a word on every number. In my reports it is an upper-case tag, `MEASURED` with the result row, `CLAIMED` with its source, `INFERRED` with the reasoning. In articles it is a plain word:

| Word | What it means | Example from these reports |
|---|---|---|
| measured | read from a committed result row of a run on this card | 14.3 s to the first token on turn nine |
| derived | computed from measured rows: a ratio, a fit, a projection | 6.3 times, from 90.5 and 14.3 s |
| claimed | someone else's number, with its source | a vendor's headline of 258 tok/s |

A cause is none of the three. Where I give one, the text says whose reading it is: mine, or the report's estimate.

That vendor headline is a good example of why the third word exists. hipfire's 258 tok/s came from a synthetic prompt; on real prose its speculative decoding lost to plain decoding past 55K tokens, in [my measurement](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md).

Each article keeps a ledger in its repository folder with the source of every number it prints. The figure tool recomputes every printed value from the committed rows and stops when one differs from the text. A correction is dated at the spot it corrects, and the old claim stays visible. To check a mean against its rows:

```bash
python3 docs/articles.py stat campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/results.jsonl \
  --field ttft_s --where kind=request --group label        # n, mean, median, min, max per label
```

## What to check before you trust a number, mine included

| Check | What to ask | How I run it here |
|---|---|---|
| The card | Was anything else on the GPU? | `gpu_exclusive.sh` before boot, residency after |
| The build | Which build, image and weights? | pins by sha256 and digest, `/props`, RUNPATH |
| The depth | How many depths, which exponent? | a ladder of four or more, log-log fit |
| The shape | Cold one-shot, or a conversation that grows? | a conversation cell after the ladder |
| The memory | Sampled or calculated? | a sampler through every boot |
| Silent failure | Could the engine fail without an error? | residency check, fault watcher |
| Completion | Did every run finish? | rows written on success only, quarantine |
| The source | Measured, derived or claimed? | a word on every number |

Most of these come out of one tool now. A multi-engine campaign spec becomes a run script that does them in order, one engine at a time:

```bash
python3 bench/core/gen_campaign.py example --multi-engine > spec.json   # edit servers, pins, workload
python3 bench/core/gen_campaign.py emit --spec spec.json                 # writes the campaign's run.sh
bash campaigns/perf/<stamp>-<slug>/run.sh                                # resumable: run the same command again
```

## What these rules do not catch

- **Later mistakes:** they did not prevent them. Several of my reports carry corrections made in November, after the rules existed; a later article in this series collects them.
- **A process that arrives mid-run:** the free-card check runs before the boot. After that, a second process has to show up in the residency check, the memory samples or a drifting repeat.
- **A second agent:** the two-conversation cache test is still built by hand for each engine, not a cell the generator emits.
- **The host-memory use in the July coding test:** unexplained. Until it is, the configurations in that report are not cleared for unattended runs.
- **Other engines:** the allocator and health-check findings are for hipfire and the Sly image. Another engine needs its own look at how it allocates and what its health endpoint touches.
- **Instruments that measure wrong:** a ruler that is itself broken is a different problem, and a later article in this series covers it.

## So, to sum up

1. A speed number from a local model is a statement about a build, a depth, a request shape and a card at one moment. If one of those is missing, I read the number as a hint, mine included.
2. Most of my wrong conclusions came from outside the model: a label, a depth, another process, a health check, a guess written as a cause. A few were caught by a second measurement, the rest by rereading the reports months later. The checks move that catch to the moment of the run.
3. Two checks are still missing as tools: the two-agent cache test and a continuous watch for a second process during the run. I reserve the right to be wrong about which trap comes next.

## How I measured

This page reports no new measurement. Every number comes from a committed report or from the committed result rows of earlier runs on this card, cited inline and listed under Sources and in Appendix A. The three data figures recompute their values from committed files with the repository's figure tool.

The setup table is the stack table in The box. The exact identifiers it abbreviates:

| Layer | Exact id |
|---|---|
| ROCm | `/opt/rocm/core-10.1`, HIP 7.16.26385, AMD clang 24.0.0git; 10.0 and 7.13 also installed; `HSA_OVERRIDE_GFX_VERSION=12.0.1` for every ROCm engine |
| Vulkan | `mesa-vulkan-drivers 26.2.6~kisak1~r` |
| llama.cpp | `latest-vulkan` = `b11448-vulkan-1.4.363.0`; `latest-rocm` = `b790cf51aa-stew675-rocm`, linked against ROCm 10.0 |
| Sly vLLM | `ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1`, reports vLLM 0.34.0; promoted 2026-11-27 |
| Native Radiance | `stilldeadcode/radiance:2.3.0`; promoted 2026-11-27; integer KV cache; not yet tested with Ornith 1.5 |
| Swap | `/dev/sdb6`, 4.7 GiB, active on 2026-12-10 with under 1 GiB in use |

**How the today column was taken.** On 2026-12-10 I ran `cat /etc/os-release`, `uname -r`, `cat /opt/rocm/core/.info/version`, `hipconfig --version`, `clang --version`, `dpkg -l mesa-vulkan-drivers`, `swapon --show` and `readlink` on the two promoted llama.cpp build links. Engine and image versions come from the committed pin file and upgrade logs, not from what happens to be installed.

**Provenance.** Every number is measured on this card unless the text calls it derived or claimed; where I give a cause, the text says it is my reading or the report's. The derived values on this page:

- the ratios between measured pairs: the engine gap at the two depths, the cold-to-cached ratios, the conversation-to-cold ratio;
- the growth of the engine gap, from the two ratios;
- the reports' own percentages for the shallow tie and the deep decode lead;
- the distance of the 164K projection past the last measured depth;
- the VRAM to spare in the memory figure, and that figure's conversion from MiB to GiB;
- the per-token cache sizes, which are arithmetic on the model file's layer layout, not a sample.

## Sources

Every document this page is written from, in the public repository:

- [`CLAUDE.md`](https://github.com/dp-craft/r9700/blob/main/CLAUDE.md): the hardware fixpoints, the iron rules 1, 2, 7 and 13 to 19, the current models.
- [`stack/serve/images.conf`](https://github.com/dp-craft/r9700/blob/main/stack/serve/images.conf): the pinned Sly and Radiance images.
- [`docs/guides/vllm/versions.md`](https://github.com/dp-craft/r9700/blob/main/docs/guides/vllm/versions.md): which engine, image and model produced which measured row; Sly 1.14.1 reports vLLM 0.34.0; Radiance 2.3.0 with an integer KV cache and a YAML config; the Ornith 1.5 run on Radiance 1.16.0 at 32,511 MiB peak, not desktop-safe.
- [`stack/serve/vllm/UPGRADES.md`](https://github.com/dp-craft/r9700/blob/main/stack/serve/vllm/UPGRADES.md) and [`stack/serve/radiance/UPGRADES.md`](https://github.com/dp-craft/r9700/blob/main/stack/serve/radiance/UPGRADES.md): the promotions to Sly 1.14.1 and Radiance 2.3.0, and what is untested on them.
- [`stack/gpu/gpu_exclusive.sh`](https://github.com/dp-craft/r9700/blob/main/stack/gpu/gpu_exclusive.sh): the free-card check, its default floor, the GET unload and the two-process kill.
- [`stack/gpu/vram_sampler.py`](https://github.com/dp-craft/r9700/blob/main/stack/gpu/vram_sampler.py): the memory sampler.
- [`bench/core/gen_campaign.py`](https://github.com/dp-craft/r9700/blob/main/bench/core/gen_campaign.py): the campaign generator: pins preflight, depth ladder of four or more, conversation cell, residency check, fault watcher, quarantine, drift check.
- [`bench/core/capture_engine.py`](https://github.com/dp-craft/r9700/blob/main/bench/core/capture_engine.py): the prober and its conversation mode.
- [`bench/core/gguf_kv.py`](https://github.com/dp-craft/r9700/blob/main/bench/core/gguf_kv.py): the hybrid-aware KV calculator, a planning bound only.
- [`docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md): the refused boot on a shared card, its re-collection, the disabled sentinel and the open sentinel work (§2c, methodology note, §5); vLLM about 25% ahead on decode at about 98K after losing at 8K (summary, §2d).
- [`docs/findings/llamacpp/2026-07-10-1810-rdna4-r9700-tuning-optimum.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-10-1810-rdna4-r9700-tuning-optimum.md), [`docs/findings/llamacpp/2026-07-11-1833-sweep-35b-rocm-vs-vulkan.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-11-1833-sweep-35b-rocm-vs-vulkan.md) and [`docs/findings/llamacpp/2026-07-11-1844-campaign-combo35b.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-11-1844-campaign-combo35b.md): the ROCm build directory under two release numbers.
- [`docs/articles/CANDIDATES.md`](https://github.com/dp-craft/r9700/blob/main/docs/articles/CANDIDATES.md): the errata entry that records the naming conflict.
- [`docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md): the empty build field, the 260 against 64 KiB per token, the unsampled 29.0 GiB and its correction.
- [`docs/findings/rocm-driver/2026-10-07-0749-rocm-10.1-vs-10.0-7.13.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/rocm-driver/2026-10-07-0749-rocm-10.1-vs-10.0-7.13.md): ROCm 10.1 active, the llama.cpp ROCm binaries resolving 10.0.
- [`docs/findings/llamacpp/build-checks/`](https://github.com/dp-craft/r9700/tree/main/docs/findings/llamacpp/build-checks): the build checks before a promotion.
- [`docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md): the depth tables, fits and the ±27% repeatability note (§3.1, §3.2), the run-to-run decode spread (§4.3), the cache that keeps one conversation (§3.6) and its tracer check (§9b), the fault with a healthy endpoint (§4.1), the paging under contention (§5.3), the vendor headline (§10), the tie at shallow depth (§9b).
- [`campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation/`](https://github.com/dp-craft/r9700/tree/main/campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation): the campaign behind the hipfire report.
- [`docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md): the 42.7 against 3.1 s warm-prefix result; the ROCm build's 8 tok/s dead end.
- [`docs/findings/radiance/2026-09-12-1055-vllm-radiance-r9700-evaluation.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/radiance/2026-09-12-1055-vllm-radiance-r9700-evaluation.md): the 43.9 against 2.5 s warm-prefix result (finding 17).
- [`docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md) and [`campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash): the growing conversation and Figure 3, the aborted boot, the fault tally.
- [`docs/findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md), [`campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/summary.md`](https://github.com/dp-craft/r9700/blob/main/campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/summary.md) and [`results/vram.jsonl`](https://github.com/dp-craft/r9700/blob/main/campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/vram.jsonl): the sampled host memory in every configuration and Figure 4 (§Health; the digest's per-cell table; the earlier boots).
- [`docs/findings/quality/2026-07-13-1138-27b-quality-tuning.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/quality/2026-07-13-1138-27b-quality-tuning.md): the runaway explained by a guess, and its two corrections.
- [`docs/findings/llamacpp/2026-07-16-0927-mtp-sampler-tax.md`](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-16-0927-mtp-sampler-tax.md) and [`campaigns/perf/2026-07-16-0927-mtp-sampler-tax/`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-07-16-0927-mtp-sampler-tax): the run that showed what the draft settings do.
- [`docs/articles.py`](https://github.com/dp-craft/r9700/blob/main/docs/articles.py) and [`bench/core/figures.py`](https://github.com/dp-craft/r9700/blob/main/bench/core/figures.py): the number checks and the figure tool.
- The three other articles on this site: [the 27B engine journey](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/), [one vLLM flag](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/), [what to hand a free local model](https://dp-craft.github.io/r9700/articles/what-to-hand-a-free-local-model/).

## Reproduce

The repository is [dp-craft/r9700](https://github.com/dp-craft/r9700). The rules live in [`CLAUDE.md`](https://github.com/dp-craft/r9700/blob/main/CLAUDE.md) under "Iron rules". The three data figures rebuild from committed files:

```bash
python3 bench/core/figures.py check  --spec docs/articles/s1-1-rules-behind-every-r9700-number/figures.json
python3 bench/core/figures.py render --spec docs/articles/s1-1-rules-behind-every-r9700-number/figures.json --png
```

The free-card check, the sampler and the conversation probe run as shown in the sections above. A full campaign with every check comes from `gen_campaign.py example --multi-engine`, edited for your servers.

## Appendix A: the rules, the incidents and where they are written down

The repository numbers its rules; this page orders them by the life of a measurement.

| Here | Repository rule | Incident | Report |
|---|---|---|---|
| The card is free | 14 | 2026-09-12: a 114,688-token window refused while another session's llama-server held memory | [window budgets](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md), methodology note |
| The build is read from the machine | 2 | 2026-07-10 and 2026-07-11: one ROCm build directory under two release numbers; 2026-07-12: empty build field | [tuning optimum](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-10-1810-rdna4-r9700-tuning-optimum.md); [sweep](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-11-1833-sweep-35b-rocm-vs-vulkan.md); [combination](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-11-1844-campaign-combo35b.md); [context limit](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md) |
| The build is read from the machine | 2 | 2026-10-07: ROCm 10.1 active, llama.cpp ROCm binaries load ROCm 10.0 | [ROCm 10.1 audit](https://github.com/dp-craft/r9700/blob/main/docs/findings/rocm-driver/2026-10-07-0749-rocm-10.1-vs-10.0-7.13.md) |
| Curves, not points | 16 | 2026-09-10: llama.cpp's lead over hipfire 1.9 times at 18K, 7.4 times at 73K | [hipfire](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md), §3.2 |
| Conversations that grow | 17 | 2026-09-10: a 400-character follow-up as slow as a cold first turn with two agents | [hipfire](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md), §3.6 |
| Memory is sampled | 7 | 2026-07-12: 260 KiB per token assumed, 64 in fact; 29.0 GiB printed without a sample | [context limit](https://github.com/dp-craft/r9700/blob/main/docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md), banner |
| Silent failures are looked for | 15 | 2026-09-10: paging with no log line; 7 of 19 boots faulted with health ok | [hipfire](https://github.com/dp-craft/r9700/blob/main/docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md), §5.3 and §4.1 |
| Interrupted runs stay out | 18 | 2026-10-22: a boot stopped when the session that launched it was torn down | [Sly MXFP4 drafter](https://github.com/dp-craft/r9700/blob/main/docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md), failed rows |
| Every number has a source word | 1 | 2026-07-13: a runaway blamed on draft tuning by a guess; corrected 2026-07-16 and 2026-11-23 | [quality tuning](https://github.com/dp-craft/r9700/blob/main/docs/findings/quality/2026-07-13-1138-27b-quality-tuning.md), finding 3 |

Two repository rules have no incident in the reports above. Rule 13 is a capacity bound for this card: a Q5_K_M model with a 16-bit cache fits up to about 140K tokens of window, a pessimistic bound, and the July coding test ran one at 163,840 with the host-memory use described above and no margin. Rule 19 keeps temporary results in the project's own ignored folders instead of the machine's `/tmp`, which a restart clears.

## Appendix B: models and exact ids

| Model | Where it runs | Exact id or file |
|---|---|---|
| Qwen3.8-27B, 4-bit MXFP4 | Sly vLLM | `RedHatAI/Qwen3.8-27B-MXFP4` at `16a86728`, drafter `syvai/Qwen3.8-27B-DFlash2-W4A16` |
| Qwen3.8-27B, 4-bit | native Radiance | `StillDeadcode/qwen3.8-27b-iqr-v4`, file `qwen3.8-27b-iq4r-l-v4.rad` |
| Qwen3.8-27B, 4-bit GGUF | llama.cpp | `UD-Q4_K_XL` |
| Qwen3.5-35B-A3B | Sly vLLM | `amd/Qwen3.5-35B-A3B-MXFP4` at `2e19c657` |
| Ornith-1.5-35B-A3B | native Radiance | `keptn/ornith-1.5-35b-a3b-w4a8` at `cfed0f8f` |
| Qwen3.6-35B-A3B | llama.cpp through llama-swap | GGUF `Q4_K_M` |
| Qwen3.6-27B (earlier checkpoint) | llama.cpp, July | `Qwen3.6-27B-MTP-Q4_K_M.gguf`, `Qwen3.6-27B-Q4_K_S.gguf` |

## Glossary

- **Prefill** or prompt reading is processing the prompt; its speed is prompt tokens per second until the first generated token. **Decode** is generating tokens after that.
- **Time to first token** is the wait from sending a request to the first generated token; on a long prompt it is mostly prefill.
- **KV cache** is the stored attention state of the tokens read so far. **Prefix caching** reuses it when a new request starts with the same tokens.
- **Context depth** is how many tokens are already in the conversation when a request is served.
- **Draft head, drafter** propose a few tokens ahead for the big model to check in one step (speculative decoding).
- **GTT** is host memory that the GPU can address; use of it while VRAM is not full is what Figure 4 shows.
- **RUNPATH** is the library search path written into a Linux binary when it is linked.
- **llama-swap** is the model switcher in front of my llama.cpp servers; it starts and stops them on demand, for my agent sessions as well as for a benchmark.
- **hipfire, vllm-radiance, Sly, Radiance** are engines for this GPU family: hipfire a separate engine with hand-written kernels, vllm-radiance and Sly two vLLM images with Radiance kernels, native Radiance its own engine.

## Corrections

None yet.

## Disclosure

I bought the card myself and have no affiliation with AMD, the llama.cpp, hipfire, vLLM or Radiance projects, the image maintainers or any model publisher. The measurements, the analysis and the conclusions are mine. An LLM agent drafted this text from my own measurement reports; I edit it and I own every claim in it. The data and the reports are in the public repository linked under Reproduce.
