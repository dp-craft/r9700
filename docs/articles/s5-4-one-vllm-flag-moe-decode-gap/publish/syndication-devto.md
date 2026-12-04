---
title: "One vLLM flag took a 35B MoE from 16.6 to 110.2 tok/s at 10k context"
published: false
description: "On one AMD Radeon AI PRO R9700, vLLM's default MoE backend unpacked all 256 experts on every decode step. One flag took decode from 16.6 to 110.2 tok/s at 10k context, at a cost in prompt speed."
tags: vllm, rocm, amd, localllm
canonical_url: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/
---

*Originally published at [https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/).*

**On one AMD Radeon AI PRO R9700 the bottleneck was a default backend, not the card. The fix costs prompt speed, and so far it is a speed result only.**

*Peter Dajka · 2026-12-03 · independent, self-purchased hardware*

I wanted a faster coding model on my 32 GB Radeon AI PRO R9700. A 35B mixture-of-experts model looked like the obvious pick: it has 35 billion parameters, but only about 3 billion of them work on any one token. It should outrun the dense 27B model I normally serve on the same card.

On vLLM it did the opposite. It generated about 16 tokens per second, several times slower than the 27B, and the rate was the same at 10k tokens of context as at 100k.

The card was fine. vLLM's default backend for this model's 4-bit expert weights unpacks every expert of every layer on every decode step. One flag selects a backend that does not, and decode went from 16.6 to 110.2 tok/s at 10k context. The flag has a price, and I got two things wrong on the way to it.

## The short version

- With vLLM's default backend, the 35B decoded at about 16 tok/s, no matter how deep the context was.
- Adding `--moe-backend triton_unfused` raised that to between 67 and 110 tok/s, depending on context depth, with a drafter model and one request at a time.
- The flag makes prompt reading 14 to 21% slower, so a cold request with a short reply at deep context gains little.
- I have not verified the flag's output: it keeps the values passed between layers in 16-bit where the checkpoint was built for 4-bit, and all I have is a smoke test that ran out of tokens.
- Look for `Using 'EMULATION' Mxfp4 MoE backend` in your boot log; if it is there, try the flag and compare outputs on your own prompts before you rely on it.

![Paired horizontal bars for 10k, 50k and 100k tokens of context. Decode with the default backend: 16.6, 15.4 and 15.8 tokens per second. Decode with the flag: 110.2, 92.9 and 67.3, which is 6.6, 6.0 and 4.2 times faster. A second panel shows prefill falling with the flag from 5,739 to 4,946, from 4,740 to 3,721 and from 3,679 to 3,175 tokens per second, a drop of 13.8, 21.5 and 13.7 percent.](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/img/F1-2x.png)

> **Figure 1.** Decode speed (left) and prefill speed (right) with the default backend and with the flag, at three context depths. The decode gain shrinks as the context grows, and the prefill cost is there at every depth.

All of this comes from one long day of measuring: five configurations of the model, 45 timed requests, and a read through the backend selection code.

Two things about the setup matter for the story. I run vLLM from a community container image for AMD cards, `ghcr.io/slybase/vllm-sly-radiance`, Sly for short. And the model runs with a drafter: a small second model that proposes the next few tokens, so the big model checks several in one step.

## The default backend unpacks all 256 experts on every decode step

The first clue was the flat line. Attention has about ten times more to look at when the context grows from 10k to 100k tokens, so decode normally slows down. Here it stayed at about 16 tok/s. Something that does not depend on the context was eating each step.

So I opened the vLLM source inside the image and read how it picks the code that runs the expert layers. vLLM calls that code the MoE backend, and it picks one from a priority list.

The model's expert weights are stored in MXFP4, a 4-bit format, and the checkpoint is built to run with 4-bit activations too, the values passed between layers. vLLM has native kernels for that combination, but the two it ranks first need other hardware: one is gated on AMD's `gfx950`, the other on Nvidia's CUDA. My card is `gfx1201`.

Next in line is a backend called `EMULATION`, which runs anywhere. vLLM ranks it above every kernel that would keep the 4-bit weights but run the activations in 16-bit, so it never gets as far as those by itself.

Emulation means this: before a layer computes anything, it converts the 4-bit weights of all 256 experts to 16-bit, uses the few experts the router picked, and throws the 16-bit copy away. The next layer does the same. So do all 40 layers, on every step.

![Flowchart of one decode step through one expert layer. The router picks 8 of 256 experts. Default backend, EMULATION: unpack all 256 experts, run the routed experts, discard the unpacked copy. With the flag, triton_unfused: routed experts, no full unpack. Both paths lead on to the next of 40 layers.](https://raw.githubusercontent.com/dp-craft/r9700/main/docs/articles/s5-4-one-vllm-flag-moe-decode-gap/publish/img/M1.svg)

> **Figure 2.** One decode step through one expert layer, by backend. The left path is read from the code and the right one is inferred from the step time (about 27 ms is too short to write 64 GB of copies at the card's listed bandwidth); neither was profiled.

How much work the left path is can be estimated from the model's dimensions: about 96 GB of memory traffic per step, most of it the 16-bit copies being written. At the 640 GB/s the card is listed with, that alone takes about 150 ms. The step time I derived from the measurements is about 173 ms. The appendix of the [full article](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/) has the arithmetic.

The match is the strength of the explanation. It is not proof, because I did not profile a step.

It does explain two odd facts at once. Decode is flat because the unpacking does not care how long the context is. And prefill looked healthy, because one unpacking pass serves thousands of prompt tokens at a time.

This is the part that carries over to other setups. An emulated path makes a model with 3 billion active parameters pay for all of its experts on every step. The advantage you chose the model for is gone, and nothing in the output tells you. Two lines in the boot log do:

```text
Using 'EMULATION' Mxfp4 MoE backend
Using OCP_MXQuantizationEmulationTritonExperts MOE backend. This will dequantize weights on the fly
```

## My first test cleared the backend, and it was wrong

The code offered one way out: a backend called `triton_unfused`, which passes the GPU check on my card and accepts this model. It runs the activations in 16-bit, and vLLM has taken it out of its automatic list, with the comment `TRITON_UNFUSED has bug with MTP support`, so it is never chosen by default. A flag can still force it.

It was untested on my card, so I wrote down a prediction first: a decode step should fall to 40 to 60 ms.

Then I tested it the clean way, or so I thought: no drafter, just the model, default backend against the flag. Without a drafter a step produces one token, so the predicted step time means 17 to 25 tok/s. At 10k context I got 8.7, against 6.2 on the default backend. Faster, but far short of that. For a while my notes said the default backend was not the main cause.

The second test, with the drafter back on, overturned that. And the reason the first test misled is one line in its boot log:

```text
Capturing CUDA graphs (FULL): 0it
```

vLLM normally captures the whole decode step as one replayable graph, which removes the overhead of launching its many small GPU kernels one by one. These servers had captured none, so every step launched its kernels one at a time. How much that cost each backend I did not measure. What it settles is that this pair does not measure what the backend costs.

![Flowchart: the prediction of 40 to 60 ms leads to two tests. First test, no drafter: no decode graph captured, 6.2 vs 8.7 tok/s, not a backend measurement. Second test, with drafter: decode graph captured, 16.6 vs 110.2 tok/s, the default backend was the cause.](https://raw.githubusercontent.com/dp-craft/r9700/main/docs/articles/s5-4-one-vllm-flag-moe-decode-gap/publish/img/M2.svg)

> **Figure 3.** The same flag, tested twice. Rates are decode at 10k context, default backend against the flag; only the test with the drafter had captured its decode graph.

Why the runs without a drafter captured no graph is still open. My only lead is the list of graph sizes in my launch configuration, which starts at 8 tokens per step: a drafter step checks 8 tokens, a plain step only one. That is a guess, and not a strong one; I have not tested it.

So the runs without a drafter stay out of every conclusion below.

## With the drafter running, the flag cut a decode step from about 173 to 27 ms

The comparison that counts has both servers in the same state: same drafter, graphs captured, one flag apart.

Decode at 10k context went from 16.6 to 110.2 tok/s, 6.6 times faster. My prediction for this setup had been 40 to 80 tok/s, so I was too low.

The gain narrows with depth. At 100k the flag run decodes at 67.3 tok/s, 4.2 times the default's 15.8. That is what I would expect: with the unpacking gone, the real work of a step shows, and part of it grows with the context.

*Was the drafter just luckier in the second run?*

No. Both runs kept almost the same number of tokens per step, 2.88 and 2.95. What changed is the time each step takes, which I derive from those counters and the decode rate.

![Paired horizontal bars for 10k, 50k and 100k tokens of context. A decode step with the default backend takes about 173, 187 and 182 milliseconds, just right of a vertical line at 150 milliseconds that marks the estimated floor for unpacking all experts. With the flag a step takes about 27, 32 and 44 milliseconds.](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/img/F4-2x.png)

> **Figure 4.** Derived time per decode step. With the default backend every step sits just above the estimated unpacking floor. With the flag a step is several times shorter and grows with context.

Three requests per depth is a small sample, and the spread shows it: at 50k with the flag, single requests ranged from 76 to 111 tok/s. The dots in Figure 1 show every request, and the full article lists them in an appendix.

## The flag slows prompt reading, so deep cold requests gain least

*So is the flag free?*

No. Prefill is 14 to 21% slower with it, at every depth I measured. I have not profiled why.

For a cold request that matters more the deeper the context is, because reading the prompt is then most of the wait. With a 256-token reply at 10k context, the whole request dropped from 17.1 s to 4.4 s.

At 100k it dropped from 43.1 s to 34.7 s. Almost all of that time is prompt reading, the part the flag makes slower.

![Stacked horizontal bars, two backends at three context depths, each split into the time to read the prompt and the time to generate 256 tokens. Totals, default backend against the flag: 17.1 and 4.4 seconds at 10k, 27.1 and 16.1 at 50k, 43.1 and 34.7 at 100k. Reading the prompt takes 0.28, 2.85 and 4.22 seconds longer with the flag.](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/img/F5-2x.png)

> **Figure 5.** Where a cold request with a 256-token reply spends its time. The flag shrinks the generation part and stretches the prompt part, so the deeper the context, the smaller the gain.

The same trade decides very short replies. The flag adds waiting time before the first token and wins it back with every token after. By my estimate it comes out ahead after about 7 generated tokens at 10k context and about 88 at 100k. Below that, the default backend is faster. The full article has the curves in an appendix.

Keep in mind that cold prompts are the worst case. In a coding session most of the prompt is cached from the turn before and only the new part is read. I did not measure that pattern.

## My verdict that no 35B reaches 200 tok/s here fell the same day

My goal for a 35B was about 200 tok/s, roughly twice what the dense 27B gives me. It was a goal, not a limit of the card.

With the flag, the model did 110.2 tok/s at best, and I wrote in my report that no 35B candidate had a real chance of getting there on this card. Then I stopped tuning.

The arithmetic behind that, in the form I corrected later, goes like this: at about 27 ms per step, 200 tok/s takes 5.4 tokens per step, and the drafter delivers 2.95.

The verdict was wrong, and it did not survive the day. My search had missed a model in another engine's list. Radiance is a separate, native inference engine for these AMD cards, with its own model format and no vLLM inside. Its model list has Ornith 1.5, another 35B mixture-of-experts model, with an official single-card configuration (`keptn/ornith-1.5-35b-a3b-w4a8`).

On the same card and the same probe it decoded at 219.8 tok/s at 10k context and 205.0 at 50k. At 100k it fell to 174.5.

![Dot plot of nine requests of Ornith-1.5-35B-A3B on native Radiance 1.16.0 at 10k, 50k and 100k tokens of context, on an axis from 140 to 240 tokens per second. The means are 219.8, 205.0 and 174.5 tokens per second; a vertical line marks the 200 tokens per second goal.](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/img/F6-2x.png)

> **Figure 6.** Decode of a different 35B stack on the same card, every request and the mean per depth; the axis starts at 140, not zero. The dots are hollow because I recomputed these rates from the request times, the way the vLLM rates are defined; this engine's rows store its own server-side timing.

This does not show that Radiance beats vLLM. Model, engine, weight format, activation precision and drafter all changed at once, and I have not tested Ornith's coding quality at all. What it shows is narrower: the card can do it, and my "no" was a statement about where I had looked.

## What to run

This applies to what I measured: one R9700, this model, this vLLM build, a drafter, one request at a time, 10k to 100k tokens of context.

First check which backend you have, and whether the decode graph was captured:

```bash
grep -E "Mxfp4 MoE backend|dequantize weights on the fly|Capturing CUDA graphs" <your-vllm-log>
```

If the log says `EMULATION`, add the flag to your serve command and boot again:

```bash
vllm serve <model> <your usual options> --moe-backend triton_unfused
```

The log should then say `Falling back to 'TRITON_UNFUSED' with BF16 activations`. That line is the normal behaviour of this path, not an error, and it names the risk.

The checkpoint was quantised to run with 4-bit activations, and the default backend imitates that rounding. The flag's backend keeps them in 16-bit floats (BF16). On paper that is the more precise of the two, so I do not expect garbage. But it is not the arithmetic the checkpoint was quantised for: its answers can differ from the default backend's, and I have not measured by how much.

| Your situation | What I would do |
|---|---|
| Log shows `EMULATION`, replies longer than about 90 tokens | Use the flag, once you have compared outputs on your own prompts. |
| Very short replies on long cold prompts | Test both; the default backend can win here. |
| No drafter, or the model's built-in draft head | Check graph capture first; I have no valid numbers for either. |
| You need 200 tok/s from a 35B on this card | Do not count on the flag; 110.2 tok/s was its best here. |

The flag is not tied to this one checkpoint. An MXFP4 build of Ornith 1.5 loaded with it on the same vLLM image and, with a drafter of its own, decoded at 95.2 tok/s at 10k context. I never ran that checkpoint on the default backend, so there is no before and after. It does not rank the two engines either: weights and drafter differ from the Radiance run too.

Neither AMD nor vLLM recommends this flag. The only recommendation I found is a community model card. In my own setup the launcher profile for this model defaults to `EMULATION`, and the start script I wrote on top of it adds the flag; both are archived now that I serve Ornith on Radiance.

## What I did not measure

- **Output correctness with the flag.** All I have is a smoke test: one short prompt on each run with the flag, cut off at its 300-token limit while the model was still thinking. The comparison that would settle it, greedy outputs of both backends side by side, is not done; until it is, this is a speed result.
- **Anything without a drafter.** Those runs captured no graph, so the plain single-token gain is unknown.
- **The built-in draft head with the flag.** Not tried on this model. vLLM's own selection code carries the comment `TRITON_UNFUSED has bug with MTP support` (MTP is its name for the built-in head), which is why the backend is off its automatic list; no symptom is documented. On another checkpoint the draft head would not load with the flag, nor with two other backends.
- **More than one request at a time.** Batching spreads the default backend's fixed cost over several users, so the gap is probably smaller under load.
- **A fourth depth, or anything past 100k.** Three depths do not make a curve, so I fit none and project nothing.
- **Cached, growing conversations.** The prefill penalty then applies to new tokens only, so real sessions may gain more than these cold numbers.
- **A second boot, a second machine, or upstream vLLM.** One boot per backend, three requests per depth, a desktop running beside it. I did not check that plain upstream vLLM picks the same backend on this card.

## So, to sum up

1. **Read the boot log before you blame the card.** A decode rate that ignores context depth is a fixed cost per step, and here the fixed cost was a default, not the hardware.
2. **Check the baseline before you believe an A/B.** My first test compared two servers that had both booted without their decode graph, and it cost me a wrong conclusion.
3. **I reserve the right to be wrong on the mechanism.** The arithmetic fits and the flag moved decode the way I predicted, only further, but nobody has profiled a step yet.

Next in this series: a random GPU memory fault that the server's health check could not see.

## How I measured

| Part | What ran |
|---|---|
| GPU | AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`), 32 GB, 32,624 MiB reported, power cap 210 W |
| Host | Ryzen 5 3600, 31 GB RAM, kernel 7.0.0-38, CPU governor `powersave`, PCIe link 8 GT/s x16 |
| Engine | `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (`sha256:9744caf31e96…`), the Sly image: a community vLLM build for AMD cards; it reports vLLM 0.32.0 |
| Model | `amd/Qwen3.5-35B-A3B-MXFP4` at revision `2e19c657`: 40 layers, 256 experts per layer, 8 routed per token |
| Drafter | `z-lab/Qwen3.5-35B-A3B-DFlash` at `52cb554b`, 7 draft tokens per step, stock acceptance (`RADIANCE_CACTUS_DELTA=0`) |
| Serving | window 262,000 tokens, fp8 KV cache, one sequence, `--gpu-memory-utilization 0.93`, thinking on |
| Probe | chat API, one request at a time, cold unique prompts, 256 generated tokens, temperature 1.0 |
| The other stack | `stilldeadcode/radiance:1.16.0` with `keptn/ornith-1.5-35b-a3b-w4a8` at `cfed0f8f`, built-in draft head, 3 draft tokens |

**Method.** One boot per backend. One untimed warm-up, then three timed requests at each of three prompt sizes, one after another. The prompts are code-review tasks padded to about 10k, 50k and 100k tokens (10,157 to 10,159, 49,324 to 49,327 and 97,950 to 97,953 real tokens in the vLLM runs). Every prompt gets a unique prefix, so nothing is served from the prefix cache; the server counted 0 cached tokens.

**Definitions.** All times are taken on the client. Prefill is prompt tokens ÷ time to first token. Decode is (generated tokens − 1) ÷ (total time − time to first token). A rate quoted for a depth is the mean of its three requests, never a median.

**Provenance.** Every number is measured on this machine unless the text calls it derived, estimated, my guess, or someone else's figure. Derived values are ratios, differences, step times and break-even points computed from the measured requests and server counters. The cost estimate in the full article's appendix is arithmetic on the model's dimensions and a press-listed bandwidth. The Ornith rates are computed from its measured times with the same client-clock definitions; that engine's own server-side decode figures are slightly higher (219.9, 205.4 and 175.2 tok/s) and are not quoted. On the figures, a dashed or hollow shape and the word "derived" mark a computed value (a ratio, a difference, a step time), and "claimed" marks a figure that is not a measurement, such as my own goal.

**Memory.** VRAM was sampled once per second. The peak was 31,597 MiB with the default backend and 31,327 MiB with the flag, of 32,624. Neither server log has a GPU fault line. Chrome and an IDE were open on the same card during both runs.

The flag also changed how much context memory the server could reserve at boot: the KV cache pool grew from 305,666 to 448,702 tokens, 47% more. I have not traced why. With one sequence and a 262,000-token window both pools hold a full request, so it changed nothing in these runs; it would matter when serving several sequences. The Radiance run is tighter on memory than either: see the note on its headroom in the full article's appendix before you run it on a card that also drives a screen.

## Reproduce

The repository is [dp-craft/r9700](https://github.com/dp-craft/r9700). The campaign [`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly) holds the request rows of every run named here, under `results/2026-11-04-1557-35b-perf-10k-50k-100k/` (the five vLLM runs) and `results/2026-11-04-1730-ornith15-w4a8-radiance/` (Ornith). The appendices of the [full article](https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/) print every request of the three runs the story quotes, the exact commands and flags, the cost estimate and the break-even curves.

## Glossary

- **MoE (mixture of experts):** layers made of many small feed-forward "experts", of which a router picks a few per token (here 8 of 256).
- **MXFP4:** a 4-bit floating-point format in which each block of 32 values shares one 8-bit scale.
- **MoE backend:** the kernel family vLLM uses to run the expert layers; chosen automatically unless `--moe-backend` names one.
- **Drafter:** a small second model that proposes several next tokens, which the main model checks in one step (speculative decoding). DFlash is the drafter used here.
- **Built-in draft head (MTP, multi-token prediction):** a small head inside the model that drafts tokens itself.
- **CUDA graph:** a recorded sequence of GPU kernel launches replayed as one, which removes per-launch overhead. vLLM keeps the name on AMD cards.
- **Activations, BF16 activations:** activations are the values passed between layers. This checkpoint was quantised to run them in 4 bits; the flag's backend keeps them in 16-bit floats (BF16).
- **Sly:** short for `ghcr.io/slybase/vllm-sly-radiance`, the community vLLM container image for AMD cards used for every vLLM run here.
- **Radiance:** a native inference engine for these AMD cards, separate from vLLM, with its own model format.

## Disclosure

I bought the card myself and have no affiliation with AMD, the vLLM project, the image maintainers or any model publisher. The measurements, the analysis and the conclusions are mine. An LLM agent drafted this text from my own measurement reports; I edited it and I own every claim in it. The data is in the repository linked under Reproduce.

---

*© 2026 Peter Dajka (dp-craft). All rights reserved. Links and brief attributed quotes are permitted; reproducing, republishing, or commercial use without prior written permission is prohibited.*
