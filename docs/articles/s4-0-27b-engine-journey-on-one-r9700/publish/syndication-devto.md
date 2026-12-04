---
title: "A 27B coding model on one AMD card: 80 tok/s at 145K tokens of context"
published: false
description: "Five months of serving a dense 27B coding model on one 32 GB AMD Radeon AI PRO R9700: what made it fast, what lost, and why the fastest setup is the least faithful."
tags: localllm, rocm, vllm, amd
canonical_url: https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/
---

*Originally published at [https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/).*

**In July I had 28 tok/s at 32K and did not know what a draft head was. Five months and six runtimes later: what made it fast, what lost, and why the fastest setup is the least faithful.**

*Peter Dajka · 2026-12-04 · independent, self-purchased hardware*

In July I put a dense 27B coding model on one 32 GB Radeon AI PRO R9700 and asked one question. Can this card serve it at the depth of a real repository, 100K tokens of context and more, fast enough to work with?

The first answer was llama.cpp, and it was modest: 28 tok/s at 32K tokens of context, and slower the deeper I went. Five months, two model generations and six runtimes later, the same card reads a 145K-token prompt at about 2,100 tok/s and generates at about 80 tok/s.

Little of that came from tuning. It came from a second, small model that drafts tokens, and from kernels that run the 4-bit weights on the card's 8-bit matrix units. On the way two engines lost for the same reason, one fault hid behind a healthy status page, and I chose a setting by its tok/s and paid for it.

## The short version

- **Where I ended:** Qwen3.8-27B in 4-bit MXFP4 weights on a vLLM image built for this card, with a separate drafter model. Prompt reading is the larger and cleaner gain: against September's llama.cpp at a 98K prompt of the same size it rose about 3.8 times and decode 2.6 times, with different weights, engine, KV type and drafter.
- **What paid:** the drafter, worth 3.8 to 5.3 times the decode speed of the same server without it under stock acceptance, and, as I read it, kernels that use the card's 8-bit matrix units for prompt reading (not separated from the weight format).
- **What lost:** hipfire and stock vLLM. Stock vLLM's fast paths are gated on head size and platform; hipfire's 32,768-token ceiling was certified on another head count.
- **Depth changes the answer:** the first vLLM build lost to llama.cpp at 8K and was level by about 40K; the two curves cross near 38K by interpolation. Test at the depth you will work at.
- **The catch:** the fastest weight format sits 7 to 8 times further from the 8-bit reference model than the best 4-bit format I measured. If fidelity matters more to you than speed, the choice is different.

There are three honest ways to put the start next to the end, and they give different gains:

| Comparison | Prompt size | Decode, tok/s | Prompt reading, tok/s | Whole request, s |
|---|---|---:|---:|---:|
| My first day: July, Qwen3.6, no draft head | 32K → 145K | 27.8 → 80.5 | 756 → 2,125 | not comparable |
| My best July decode setup: draft head on | 32K → 145K | 55.2 → 80.5 | 717 → 2,125 | not comparable |
| Same model, same 98K prompt: Qwen3.8, September → October | 98K, both | 35.4 → 93.9 | 637 → 2,416 | 165.8 → 43.3 |

The first row includes what I learned along the way. The second is the pessimistic pairing: the depths do not overlap, and October is still faster at about 4.5 times the depth. Only the third row ran the same request shape on both sides, a cold 98K prompt and a 256-token reply, so only there is a whole-request time comparable; the two sides still differ in weights, engine, KV type and drafter.

![Two line charts against prompt size from 0 to 150K tokens. Decode: July, Qwen3.6-27B on llama.cpp without a draft head, 29.8 tokens per second at 8K, 27.8 at 32K and 25.5 at 64K; with its draft head, 55.2 at 32K. September, Qwen3.8-27B on llama.cpp with its draft head, 67.4 at 8K, 57.4 at 20K, 49.5 at 40K and 35.4 at about 98K. October, Qwen3.8-27B MXFP4 on Sly vLLM with a drafter model, 100.2 at 10K, 73.9 at 50K, 93.9 at about 98K and 80.5 at 145K. Prefill: July 831 falling to 666 tokens per second, 717 with the draft head at 32K, September 890 falling to 637, October 3,236 falling to 2,125.](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/img/F1-2x.png)

> **Figure 1.** Decode speed (top) and prompt-reading speed (bottom) against prompt size, July to October. The October line zigzags mostly because decode with a drafter follows how many drafted tokens the model accepts on each reply; depth also slows the drafter a little (about 27 steps per second at 10K, about 22 at 145K).

Everything here was measured on the one card on my desk, between July and November 2026, with a desktop session running on it.

## llama.cpp on Vulkan worked on day one, and its limits showed at depth

I expected AMD's own compute stack, ROCm, to be the fast path. llama.cpp's ROCm build was the first dead end: on prompts of 4K to 12K tokens it read at about 8 tok/s, where the Vulkan build read 831 at 8K, same model, same flags. I stopped that run after 25 minutes and did not go back. ROCm itself came back later in this story; the engine I ended on runs on it.

On Vulkan the model was the Q4_K_M file of Qwen3.6-27B, which carries a built-in draft head. A draft head lets the model propose a few tokens ahead and check them in one step. On my first day I did not know what one was, so my first numbers ran without it. Three settings decided how usable it was at 32K tokens:

| Setting | What it changed | What it cost |
|---|---|---|
| Reusing a cached prompt prefix | time to first token from 42.7 s to 3.1 s | nothing; it is built in |
| The draft head | decode from 27.8 to 55.2 tok/s | prefill 5% slower, about 1.4 GiB more VRAM |
| An 8-bit KV cache | about 2 GiB of VRAM saved | prefill 12% slower, and decode 2 to 3% higher |

The first row matters most for agent work. An agent sends the same long prefix again on every turn, and with the prefix cached the wait dropped by a factor of 13.7. Raw prompt speed only decides the first turn.

The third row is the one to remember, because it keeps coming back in this story.

![Paired horizontal bars for 32K and 64K tokens of context. Prefill with a 16-bit KV cache: 756 and 666 tokens per second. With an 8-bit KV cache: 667 and 539, which is 11.8 and 19.1 percent slower.](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/img/F3-2x.png)

> **Figure 2.** Prompt-reading speed with a 16-bit and an 8-bit KV cache in llama.cpp. The penalty grows with depth.

My reading, which I did not isolate: a quantised KV cache has to be unpacked on every attention read, and while the prompt is being read the model attends over everything read so far. The deeper the context, the more unpacking.

*So did it reach repository depth?*

It did. In a coding test at about 133K tokens it kept working and decoded at 46 tok/s with the draft head. But every configuration in that test spilled 1.5 to 2.8 GiB into host memory, on a machine without swap.

So I had a baseline that worked, a decode rate that fell with depth, and a memory picture I did not trust for unattended runs. From there the path forked:

![Flowchart of the route from July to November. July, llama.cpp on Vulkan, leads with 'decode falls with depth' to September, three engines. From there 'slow past 32K' leads to hipfire and stock vLLM, dropped, and 'flat decode at depth' leads to vllm-radiance. vllm-radiance leads with 'flat, but only 44 tok/s' to October: Sly vLLM, MXFP4, drafter. Two arrows marked 'November: how faithful?' lead to 'MXFP4: fastest, furthest' and 'Radiance 4-bit: closest, slower'.](https://raw.githubusercontent.com/dp-craft/r9700/main/docs/articles/s4-0-27b-engine-journey-on-one-r9700/publish/img/M1.svg)

> **Figure 3.** The route from July to November. Each arrow carries the finding that forced the next step.

## Two more engines lost: fast paths that did not cover my model, and other problems

In September the next model generation arrived, Qwen3.8-27B, and I went looking for an engine that would beat llama.cpp at depth.

**hipfire** is a separate engine with hand-written kernels for AMD cards. On a short prompt with a long answer it tied llama.cpp. Its prompt reading was the problem, and past 32,768 tokens it fell off a cliff:

| Prefill, tok/s | at 18K | at 73K | fitted exponent |
|---|---:|---:|---:|
| llama.cpp, 16-bit KV | 901 | 594 | −0.29 |
| llama.cpp, 8-bit KV | 853 | 424 | −0.50 |
| hipfire, two override settings | 469 | 146.7 | −0.80 |
| hipfire, defaults | 469 | 80.5 | −1.32 |

The exponent summarises a four-point fit; closer to zero is better. The decline is a step at 32,768 tokens (hipfire's dispatch ceiling), so read the exponent as a description of this range, not as a rate law. Each fit runs over four depths from 18K to 73K. Note the second row: the 8-bit KV penalty again, now as a steeper slope.

![Four lines of prefill speed against conversation depth on log axes, 18K to 73K tokens. The two llama.cpp lines, each drawn between its two printed depths, sit highest and fall gently, the 8-bit KV line faster than the 16-bit one. The two hipfire lines start together at about half of llama.cpp's speed and separate after 18K: at its defaults hipfire falls steeply between 37K and 55K, with the two override settings it falls less.](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/img/F8-2x.png)

> **Figure 4.** Prompt-reading speed of hipfire and llama.cpp against depth, from the September report's tables. Both hipfire lines start at about half of llama.cpp's speed and fall faster; at its defaults the fall is steepest in the middle of the range. The llama.cpp lines only join the two depths the report prints, so the table above carries their slopes.

Two more findings ended it. hipfire keeps the cache of one conversation only: with two agents taking turns, adding 400 characters to one of them cost 52 s, the same as its cold first turn. And 7 of 19 boots without a draft head hung on a GPU memory fault while the server's health endpoint went on answering `ok`.

**Stock vLLM** (0.29.0, installed on the host) failed differently. Its default attention backend was unusable at depth on this model. The alternative backend, Triton attention, decoded at 14 tok/s at 32K and read the prompt at 222 tok/s. One such request with a 2,048-token answer took about 292 s; llama.cpp did the same request in about 110 s.

It took me a while to see that all of these were one problem.

This model has an unusual shape: attention heads of size 256, and 24 query heads sharing 4 key-value heads. Each fast path had been written and tested for another shape, or for another vendor's card, and each fell back to something slow:

![Flowchart: Qwen3.8-27B, head size 256, 24 query heads on 4, feeds three fast paths. hipfire fast prefill, tested to 32,768 tokens, falls to an older kernel beyond. vLLM default attention, whose fast kernel needs head size 128, falls to a slow fallback kernel. vLLM Triton attention, tuned path only for Nvidia, gives slow prompt reading.](https://raw.githubusercontent.com/dp-craft/r9700/main/docs/articles/s4-0-27b-engine-journey-on-one-r9700/publish/img/M2.svg)

> **Figure 5.** One model shape, three fast paths that did not accept it. Both vLLM gates are read from the engines' source code; hipfire's gate is a 32,768-token ceiling certified on another head count.

hipfire gives no runtime sign of this; I did not check vLLM's log for the attention fallback. Each engine was fast where it had been tested, and my model was somewhere else.

## The first vLLM build that fit the card kept decode flat as the context grew

The third candidate was `vllm-radiance` 0.9.3: vLLM with Radiance kernels, written for this GPU family by an independent developer. At 8K tokens it looked like another loss: 42 tok/s against llama.cpp's 67.

> Side note: three things in this story carry the Radiance name. Radiance kernels and the native Radiance engine come from that one developer (StillDeadcode); `vllm-radiance` is vLLM built with those kernels; and Sly (`vllm-sly-radiance`, from October on) is another publisher's vLLM image whose attention backend and settings carry the name. In the fidelity section, Radiance means the native engine with its own model files.

Had I stopped there, this article would end with llama.cpp. I had a rule by then to measure at least four depths, and the picture turned around.

![Line chart of decode speed against prompt size on a log axis, 8K to about 98K tokens. llama.cpp: 67.4, 57.4, 49.5 and 35.4 tokens per second, a fitted exponent of minus 0.25 with R squared 0.96. The vllm-radiance build: 42.1, 43.4, 50.6 and 44.3, no trend (exponent 0.03, R squared 0.21). The lines cross near 38K.](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/img/F5-2x.png)

> **Figure 6.** Decode speed of llama.cpp (with its draft head) and of vllm-radiance from 8K to 98K tokens. llama.cpp falls steadily; vllm-radiance has no depth trend, and past about 38K it is the faster one.

At 98K vllm-radiance decoded at 44 tok/s and llama.cpp at 35. Where the lines cross, the two are within noise of each other.

*Why does one fall and the other not?*

I do not know. The obvious suspect is the 8-bit KV cache this llama.cpp server ran to fit its 200K window, but my July pair argues against it: there the 8-bit cache cost prompt reading and left decode level, and decode with the 16-bit cache fell with depth too. The two servers also differed in weights and window, so this compares two deployments, not two engines, and the decode slope stays open.

The build was still not the answer: decode near 44 tok/s, a window that ended at about 115K tokens, and prompt reading level with llama.cpp's past 20K. Its weights were 4-bit, but its activations stayed at 16 bits. It settled the direction anyway: vLLM with kernels for this card, and something stronger than a built-in draft head.

## A card-specific image sped up prompt reading, and a drafter took decode to 80 tok/s at 145K

In October I moved to a second community image, `ghcr.io/slybase/vllm-sly-radiance`, Sly for short. It serves MXFP4 weights, a 4-bit format. Its kernels unpack the weights in registers and run every matrix multiply on the card's 8-bit floating-point matrix units, with the activations in 8 bits too; the card has no such units for 4-bit. It keeps the KV cache in 8-bit floats as well.

The first run had no drafting at all, and it split my expectations in two. Prompt reading was two to three times faster than anything before: about 2,900 tok/s at 8K and still 1,500 at 136K. My report puts that on the 8-bit matrix path, following Sly's own performance notes; the September build, with 16-bit activations, had read prompts about level with llama.cpp past 20K. I did not separate the weight format from the kernels.

Decode was the weak side: about half of September's llama.cpp, falling to 18 tok/s at 136K.

Then I added a drafter: a small second model that proposes the next 7 tokens, which the 27B checks in one step. On that first image it ran under the image's relaxed acceptance rule, which I come back to below. Figure 7 is the fair version, from the final image and weights of the end of October: stock acceptance, with and without the drafter.

![Paired horizontal bars for three context depths. Decode without a drafter: 19.0, 19.5 and 19.1 tokens per second at 10K, 50K and 98K. With the drafter under stock acceptance: 100.2, 73.9 and 93.9, which is 5.3, 3.8 and 4.9 times faster.](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/img/F6-2x.png)

> **Figure 7.** Decode speed of the same image and weights with and without the drafter model, stock acceptance. The dots are the two requests behind each bar; the server without the drafter had a smaller window.

Without the drafter this image decoded at about 19 tok/s at every depth; with it, at 74 to 100.

That baseline is below the first image's, and the RedHat build was as slow without a drafter on the previous image too; I did not trace why. Prompt reading stayed within 2% of the run without the drafter. Its price was memory for context: on the first image the pool the server could reserve for the KV cache shrank by 20%, which still left more than twice the window.

One thing changed in how to read the numbers. With a drafter, decode speed depends on how many drafted tokens the big model accepts, and that depends on the text being written. Look at the dots in Figure 7: two requests of the same shape at 10K decoded at 91 and 109 tok/s.

What an agent really produces is a conversation that grows turn by turn, and that gained too. On the first image a conversation that grew to 131K tokens took 185 s without the drafter (one repetition; the other faulted on its last turn) and 108 s with it, with the relaxed rule still on. The prefix cache did its job: the last turn waited 14 s, against 90 s for a cold prompt of that depth.

By the end of October I ran the final form: RedHat's MXFP4 build of the same model (`RedHatAI/Qwen3.8-27B-MXFP4`), a newer Sly image, stock acceptance and a 262K window.

![Two line charts against prompt size on a log axis, 10K to 145K tokens. Prefill with the drafter: 3,236, 2,797, 2,416 and 2,125 tokens per second, a fitted exponent of minus 0.15 with R squared 0.92. Prefill with the built-in draft head: 2,964 falling to 2,017. Decode with the drafter: 100.2, 73.9, 93.9 and 80.5 tokens per second. Decode with the built-in draft head: 62.8, 73.7, 73.0 and 68.0.](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/img/F7-2x.png)

> **Figure 8.** The final setup from 10K to 145K tokens, with the separate drafter model and with the checkpoint's own draft head. Prompt reading falls slowly with depth; decode follows the drafter's acceptance, so it has no clean depth trend.

At 145K it reads the prompt at 2,125 tok/s and decodes at 80.5. The dip at 50K is acceptance, not depth: the drafter landed fewer tokens per step on that reply. On decode, the separate drafter beat the built-in draft head at three of the four depths and tied at 50K.

It is a tight fit. With my desktop running, the card peaked at 31,797 of its 32,624 MiB. That leaves about 0.8 GiB.

## Two traps on the way: a fault the health check could not see, and a speed-up that made runs slower

**The fault.** On the first October image, the first real request from my coding agent killed the engine with `HSA_STATUS_ERROR_MEMORY_FAULT` on about 12 of 21 boots. The server then hung for minutes while its health endpoint kept answering: the second engine in this story to report a dead engine as alive.

I ruled out the kernel version, the context size, the image version and buffer overruns. A pointer log gave the clue: the address that faulted was a valid buffer address with one bit cleared, bit 44.

By default the runtime places a kernel's arguments in GPU memory that the CPU writes over PCIe. One environment variable, `HIP_FORCE_DEV_KERNARG=0`, keeps them in host memory. With it, 3 of 3 boots ran clean, plus a fourth through my model switcher, at the same speed.

That proof is thin: four boots on one kernel version. Later images did not show the fault even without the variable, the runs behind Figure 8 among them, and I cannot say why. I keep it set, because I saw no speed cost in the three boots I measured. And I no longer trust a health endpoint that does not touch the GPU.

**The speed-up.** The Sly image ships with a relaxed rule for accepting drafted tokens, on by default. More drafts accepted means more tok/s, and tok/s was what I was looking at, so I left it on. This is the part I got wrong.

Then I ran a real task, a blind code review driven by a coding agent, once per setting:

| Blind code review, one run each | Stock acceptance | Relaxed acceptance |
|---|---:|---:|
| Decode speed, tok/s | 55.8 | 92.0 |
| Time for the review, s | 2,182 | 5,337 |
| Tokens generated | 120,001 | 491,925 |
| Share of tokens inside loops | 0% | 49% |
| Review score, severity-weighted, of 38 | 21 | 16 |

The relaxed setting was 65% faster per token and took 2.4 times as long. Half of what it generated was the model repeating itself inside its own reasoning. The score counts how many of the findings of a reference review each run matched, weighted by severity.

Stock drafting accepts a drafted token with the probability the big model gives it, so a repeated line always has a chance of being rejected. The relaxed rule raises that acceptance. On Sly 1.8.1, a token the model gives 0.5 or more probability is accepted with certainty, so a loop has no exit; the 1.9.1 cap restores about half of the stock escape. That is my reading of the code and the transcripts.

Setting the rule to zero restores stock acceptance. Neither of my two reviews at zero, this one and an earlier one on the previous image, looped. Since then I judge a serving setup by wall time and tokens generated on a real task. Tokens per second alone can go up while the work goes slower.

The table holds one more lesson. Under stock acceptance the real review decoded at 55.8 tok/s, well below the 74 to 100 of the short probes in Figure 8. The drafter accepted about as many tokens per step as in the probes, so acceptance does not explain the gap; I have not measured the drafter's step cost on this task.

The review is a whole agent session with tool calls, measured as the median of the server's own rate log, and I have not separated the causes. On this one review the rate was nearer 56 than 80; one task is not a forecast for real agent work.

## The fastest weight format is the least faithful 4-bit one I measured

*So is the fast setup the one to run?*

That depends on a number I only measured in November: how far each 4-bit format drifts from the 8-bit reference model. I compared next-token probabilities on 128 prompts, mostly code, as a KL divergence. Lower is closer:

![Eleven runs, one dot each with its 95% interval, on a KL divergence axis. The Q8_0 repeat sits at 0.0018, UD-Q6_K at 0.0045, IQ4R-L-V4 on Radiance at 0.0079 and the two UD-Q4_K_XL runs at 0.0164 and 0.0172. The six MXFP4 runs, from two publishers on two engines, sit between 0.0562 and 0.0662, with intervals from 0.0389 to 0.0878.](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/img/F9-2x.png)

> **Figure 9.** How far each run's next-token probabilities sit from the 8-bit reference. The 6-bit Q6_K file is there for scale; the RedHat runs without a version ran on Sly 1.11, and "full head" keeps the output layer at full precision. Every MXFP4 interval sits clear of every GGUF and Radiance 4-bit interval. Top-token agreement per run is in an appendix of the [full article](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/).

IQ4R-L-V4 is the native Radiance engine's own 4-bit format. Its file is the closest 4-bit model I have, and MXFP4 sits 7 to 8 times further out.

One engine is not the cause. Two MXFP4 builds from two publishers, one on Radiance and one on vLLM, landed in the same place, so I read the format as carrying the distance (my inference from two builds). The drafter showed no cost I could resolve, and neither did the 8-bit KV cache on llama.cpp. KV precision, as far as I can measure it, costs speed at depth and not fidelity.

What this number is not: a task score. It measures closeness on short prompts, none longer than 4.7K tokens, and I have not run my coding tests across the formats. An MXFP4 model that drifts further may still write code that passes.

The closest format has a price in speed. At 98K tokens Radiance decoded at about 74 tok/s against 94 for the fast setup, and its prompt reading was behind by a similar share. Those Radiance numbers come from a short pilot inside the fidelity run, with a different probe, so take the gap as roughly a fifth, not as a ranking.

## What to run

This applies to what I measured: one R9700 with a desktop on it, Qwen3.8-27B, one request at a time, cold prompts of about 98K tokens in the table, and as deep as 145K for the first row.

| If you need | Run | Decode at about 98K, tok/s | Prefill at about 98K, tok/s | Distance from reference |
|---|---|---:|---:|---:|
| Speed and a long window | MXFP4 on Sly vLLM, drafter, stock acceptance | 93.9 | 2,416 | 0.064 to 0.066 |
| The most faithful 4-bit model | IQ4R-L-V4 on native Radiance, drafter in the file | 74.5 | 1,867 | 0.0079 |
| No containers | Q4 GGUF on llama.cpp Vulkan, draft head, 8-bit KV | 35.4 | 637 | 0.0164 |

The three rows come from three different runs with different probes and builds; the appendices of the [full article](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/) have each one in full. The first row's distance is for its drafter runs (Sly 1.11.0 and 1.8.1), not for the 1.9.1 speed run.

**Sly vLLM.** For the first row, these are the options that matter, with the ids I ran. I measured image 1.9.1. In a short November check, 1.14.1 read prompts 1 to 2% faster than 1.9.1, with about 2.3 GiB less VRAM while serving, and it is the one I run now; its decode at depth I have not measured.

```bash
# image: ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1
# model: RedHatAI/Qwen3.8-27B-MXFP4    drafter: syvai/Qwen3.8-27B-DFlash2-W4A16
# environment of the container
HIP_FORCE_DEV_KERNARG=0      # kernel arguments in host memory: cheap insurance against the memory fault
RADIANCE_CACTUS_DELTA=0      # stock draft acceptance: the image default of 0.5 looped on a real task

# vLLM arguments
--max-model-len 262000 --max-num-seqs 1 --gpu-memory-utilization 0.93
--kv-cache-dtype fp8 --attention-backend R4D_HYBRID --enable-prefix-caching
--speculative-config.method dflash --speculative-config.model /draft
--speculative-config.num_speculative_tokens 7
```

The second line I would not leave out. The first rests on the thin proof above, and it costs nothing.

**Native Radiance.** The engine is `stilldeadcode/radiance` (1.17.0 in my run), and the model file is `qwen3.8-27b-iq4r-l-v4.rad` from the Hugging Face repository `StillDeadcode/qwen3.8-27b-iqr-v4`, with the drafter merged in. It ran a window of 260,000 tokens for two sequences, 7 draft tokens and `--gpu-headroom-mib 596`. At 98K it peaked at 32,095 MiB, closer to the limit than the Sly setup.

**llama.cpp.** Its row ran an 8-bit KV cache to fit a 200K window; with a 16-bit cache at 98K I have no measurement on this model. The Sly setup was faster at every depth I measured, so the reason to pick llama.cpp is simplicity: one binary, no container. Below 40K it decoded between 67 and 49 tok/s.

Whatever you run, three habits carry over:

1. Measure at four depths or more, the deepest at the depth you will work at.
2. Check liveness with a tiny completion, not with the health endpoint, and watch the server log for a memory fault line.
3. On llama.cpp keep the KV cache at 16-bit unless the window does not fit, and keep the prompt prefix stable so the cache can be reused. Sly's 8-bit float KV cache is a different format from llama.cpp's `q8_0`, and I did not measure what it costs there.

## What I did not measure

- **The same model across the whole path.** July is Qwen3.6-27B, September onward is Qwen3.8-27B. I never ran the new model on the July build or the old one on vLLM, so the first two comparison rows mix model, format, engine and drafter.
- **Anything past 145K on the final setup.** The window is 262K. A fill test on the earlier image reached 169K tokens with flat memory, but I have no speed curve there.
- **Task quality across weight formats.** The fidelity figure is a distance on short prompts. Whether MXFP4 writes worse code than the Radiance format is not answered.
- **A depth curve for the faithful setup.** Radiance has one point at 98K, from two requests of a pilot. Its newer version is unmeasured at depth.
- **More than one request at a time.** All probes are single requests, two or three per depth, and with a drafter two requests of the same shape can differ by a fifth. I run two sequences daily; that load is not in these numbers.

## So, to sum up

1. **Every wrong turn looked right in a short test.** The engine choice, the KV setting, the acceptance rule: each changed sign at depth or on a real task.
2. **A fast path has an address.** Three fast paths in two engines were fast for some model on some card. Read the engine's dispatch code before you believe a benchmark made on another shape.
3. **A trade, not a verdict.** Until the faithful setup has a depth curve and the formats a coding-task comparison, the last table is a choice between speed and fidelity.

I reserve the right to be wrong on the KV thread: only the July pair is a controlled comparison.

## How I measured

| Part | What ran |
|---|---|
| GPU | AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`), 32 GB, 32,624 MiB reported; the desktop session shares the card |
| Host | Ryzen 5 3600, 31 GB RAM; in July Ubuntu 24.04 and no swap |
| July | llama.cpp `b9950` (`961e4b26a`), Vulkan/RADV, `-ub 2048 -b 4096 -fa on`, window 65,536; `Qwen3.6-27B-MTP-Q4_K_M.gguf` (unsloth build); board power 250 to 297 W, no cap. The 133K coding test: llama.cpp on Vulkan, window 163,840, draft head on |
| September, hipfire | hipfire 0.3.0-beta on ROCm 10.0.0, `qwen3.8-27b.mq4-pro`, 210 W power cap; llama.cpp on Vulkan as the comparison |
| September, stock vLLM | vLLM 0.29.0 in a host environment on ROCm 10.0.0, `RedHatAI/Qwen3.8-27B-INT4` (4-bit weights, 16-bit activations), kernel 7.0.0-31 |
| September, vllm-radiance | `stilldeadcode/vllm-radiance:0.9.3` with the same INT4 checkpoint, built-in draft head with 3 draft tokens, window 114,688; against llama.cpp `b10909`, `Qwen3.8-27B-UD-Q4_K_XL`, 8-bit KV (`q8_0`), draft head on, window 200,000 |
| October 22 | `ghcr.io/slybase/vllm-sly-radiance:1.6.0-rocm10.1` on host ROCm 10.1.0, `amd/Qwen3.8-27B-Quark-AWQ-MXFP4`, fp8 KV, window 150,000; drafter `syvai/Qwen3.8-27B-DFlash2-W4A16`, 7 draft tokens, the image's relaxed draft acceptance (its default then); 210 W |
| October 30 | `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1`, `RedHatAI/Qwen3.8-27B-MXFP4` at `16a86728`, same drafter, fp8 KV, window 262,000, one sequence, `RADIANCE_CACTUS_DELTA=0`, kernel 7.0.0-38, 210 W. The run without a drafter: same image and model, window 110,000 |
| November, fidelity | reference `Qwen3.8-27B` Q8_0 on llama.cpp `b11448` with 16-bit KV; Sly 1.11.0 and 1.8.1; native Radiance 1.11.0 and 1.17.0. The Radiance file: `qwen3.8-27b-iq4r-l-v4.rad` from `StillDeadcode/qwen3.8-27b-iqr-v4`, drafter merged in, 7 draft tokens, fp8 KV, window 260,000 for two sequences, `--gpu-headroom-mib 596` |
| November, version checks | Sly 1.14.1 and Radiance 2.3.0 against the versions above, GPU clocks capped at 2350 MHz (core) and 875 MHz (memory) |

**Method.** The speed probes send a code-review task padded to the target size, with a unique prefix so nothing is served from the prefix cache (the cached-prefix row of July shares its prefix on purpose), one request at a time. Each reply is 256 tokens unless a row says otherwise. Prefill is prompt tokens ÷ time to first token on the July, October and vllm-radiance rows; the September llama.cpp rows report the server's own prompt timing, which at 98K is about 3% faster than that ratio (636.6 against 618.6). Decode is the generation rate after the first token. A rate quoted for a depth is the mean of its requests (two or three), except the hipfire rows (medians of five runs) and the blind review (a median of the server's rate log). Depths are named by their nominal size; the real token counts are in an appendix of the full article. My first prefill numbers in July came from prompts of 51 to 99 tokens and read about 200 tok/s; a fixed cost per request dominates at that size, so I discarded them.

**Fits.** An exponent is the slope of a straight-line fit of log rate against log prompt size, over four depths. The figure tool computes it on the nominal sizes, so it can differ in the second decimal from a fit on the real token counts. I project nothing beyond the deepest measured point.

**Provenance.** Every number is measured on this machine unless the text calls it derived, fitted, my reading, or someone else's. Derived values are ratios, differences and fits computed from measured requests. On the figures a dashed line and the word "derived" mark a computed value. The hipfire table and the blind review table are copied from my reports of those runs; their per-request rows are not in a form the figure tool reads.

**Memory.** VRAM and host-memory spill were sampled during every run, never calculated; an appendix of the full article lists the peaks for the runs that have a memory column.

## Reproduce

The repository is [dp-craft/r9700](https://github.com/dp-craft/r9700). Each stage has a campaign folder with the request rows, and an appendix of the [full article](https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/) lists them with the launch configuration. The projects: [llama.cpp](https://github.com/ggml-org/llama.cpp), [Sly vLLM](https://github.com/slybase/vllm-sly-radiance), [native Radiance](https://codeberg.org/StillDeadcode/radiance); the models are on Hugging Face under the ids in the setup table.

The July server without my wrapper, on a Vulkan build of llama.cpp `b9950`:

```bash
llama-server -m <path>/Qwen3.6-27B-MTP-Q4_K_M.gguf -c 65536 -np 1 -ub 2048 -b 4096 -fa on \
  --spec-type draft-mtp      # the draft head; the KV cache stays at its 16-bit default
```

The October server through my wrapper, which resolves to the container environment and vLLM arguments listed in the full article:

```bash
IMAGE=ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1 PROFILE=sly-redhat/redhat-mxfp4-dflash \
  MAXLEN=262000 MAXSEQS=1 CACTUS_DELTA=0 bash stack/serve/vllm/serve_vllm.sh start
```

## Glossary

- **Prefill** is reading the prompt; its speed is prompt tokens per second until the first generated token. **Decode** is generating tokens after that.
- **KV cache** is the stored attention state of the tokens read so far. It can be kept in 16-bit floats (`f16`), 8-bit floats (`fp8`), or quantised 8-bit forms (`q8_0` in llama.cpp, integer 8-bit in newer Radiance).
- **Draft head** is a small prediction head inside the checkpoint that proposes the next few tokens (multi-token prediction, MTP). **Drafter model** is a separate small model that does the same from outside (here DFlash2, 7 tokens per step). In both cases the big model checks the proposal in one step.
- **Draft acceptance** is the rule by which the big model keeps or rejects a drafted token. Stock acceptance leaves the output distribution unchanged; the relaxed rule in the Sly image (`RADIANCE_CACTUS_DELTA` above zero) trades that for speed.
- **MXFP4** is a 4-bit floating-point weight format. Here it runs with 8-bit activations, so the matrix multiplies use the card's 8-bit floating-point matrix units.
- **IQ4R-L-V4** is the 4-bit weight format of the native Radiance engine's own model files (`.rad`).
- **Radiance, vllm-radiance, Sly**: Radiance is a set of kernels and a native engine for this GPU family by one developer; `vllm-radiance` is vLLM built with those kernels; Sly (`vllm-sly-radiance`) is another publisher's vLLM image whose attention backend and settings carry the name.
- **KL divergence** measures how far one model's next-token probabilities are from another's; zero means identical.
- **Host spill** is GPU-mapped host memory (GTT) used when an allocation does not land in VRAM.

## Disclosure

I bought the card myself and have no affiliation with AMD, the llama.cpp, hipfire, vLLM or Radiance projects, the image maintainers or any model publisher. The measurements, the analysis and the conclusions are mine. An LLM agent drafted this text from my own measurement reports; I edited it and I own every claim in it. The repository linked under Reproduce holds the data.

---

*© 2026 Peter Dajka (dp-craft). All rights reserved. Links and brief attributed quotes are permitted; reproducing, republishing, or commercial use without prior written permission is prohibited.*
