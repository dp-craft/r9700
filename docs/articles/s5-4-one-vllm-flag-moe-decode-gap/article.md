<!-- article
id: S5.4
version: 3
updated: 2026-12-03
published: none
skeleton: docs/analysis/series-s5-vllm-radiance.md
plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
-->

# One vLLM flag took a 35B MoE from 16.6 to 110.2 tok/s at 10k context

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

![Paired horizontal bars for 10k, 50k and 100k tokens of context. Decode with the default backend: 16.6, 15.4 and 15.8 tokens per second. Decode with the flag: 110.2, 92.9 and 67.3, which is 6.6, 6.0 and 4.2 times faster. A second panel shows prefill falling with the flag from 5,739 to 4,946, from 4,740 to 3,721 and from 3,679 to 3,175 tokens per second, a drop of 13.8, 21.5 and 13.7 percent.](img/F1.svg)

> **Figure 1.** Decode speed (left) and prefill speed (right) with the default backend and with the flag, at three context depths. The decode gain shrinks as the context grows, and the prefill cost is there at every depth.

All of this comes from one long day of measuring: five configurations of the model, 45 timed requests, and a read through the backend selection code.

Two things about the setup matter for the story. I run vLLM from a community container image for AMD cards, `ghcr.io/slybase/vllm-sly-radiance`, Sly for short. And the model runs with a drafter: a small second model that proposes the next few tokens, so the big model checks several in one step.

## The default backend unpacks all 256 experts on every decode step

The first clue was the flat line. Attention has about ten times more to look at when the context grows from 10k to 100k tokens, so decode normally slows down. Here it stayed at about 16 tok/s. Something that does not depend on the context was eating each step.

So I opened the vLLM source inside the image and read how it picks the code that runs the expert layers. vLLM calls that code the MoE backend, and it picks one from a priority list.

The model's expert weights are stored in MXFP4, a 4-bit format, and the checkpoint is built to run with 4-bit activations too, the values passed between layers. vLLM has native kernels for that combination, but the two it ranks first need other hardware: one is gated on AMD's `gfx950`, the other on Nvidia's CUDA. My card is `gfx1201`.

Next in line is a backend called `EMULATION`, which runs anywhere. vLLM ranks it above every kernel that would keep the 4-bit weights but run the activations in 16-bit, so it never gets as far as those by itself.

Emulation means this: before a layer computes anything, it converts the 4-bit weights of all 256 experts to 16-bit, uses the few experts the router picked, and throws the 16-bit copy away. The next layer does the same. So do all 40 layers, on every step.

```mermaid
flowchart LR
  S["One decode step"] --> R["Router picks 8 of 256"]
  R --> A1
  R --> B1
  subgraph A["Default backend: EMULATION"]
    A1["Unpack all 256 experts"] --> A2["Run the routed experts"] --> A3["Discard the unpacked copy"]
  end
  subgraph B["With the flag: triton_unfused"]
    B1["Routed experts, no full unpack"]
  end
  A3 --> N["Next of 40 layers"]
  B1 --> N
```

> **Figure 2.** One decode step through one expert layer, by backend. The left path is read from the code and the right one is inferred from the step time (about 27 ms is too short to write 64 GB of copies at the card's listed bandwidth); neither was profiled.

How much work the left path is can be estimated from the model's dimensions: about 96 GB of memory traffic per step, most of it the 16-bit copies being written. At the 640 GB/s the card is listed with, that alone takes about 150 ms. The step time I derived from the measurements is about 173 ms. Appendix C has the arithmetic.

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

```mermaid
flowchart TD
  pred["Prediction: 40 to 60 ms"] --> plain["First test: no drafter"]
  pred --> draft["Second test: with drafter"]
  plain --> missing["No decode graph captured"]
  draft --> captured["Decode graph captured"]
  missing --> low["6.2 vs 8.7 tok/s"]
  captured --> high["16.6 vs 110.2 tok/s"]
  low --> void["Not a backend measurement"]
  high --> cause["Default backend was the cause"]
```

> **Figure 3.** The same flag, tested twice. Rates are decode at 10k context, default backend against the flag; only the test with the drafter had captured its decode graph.

Why the runs without a drafter captured no graph is still open. My only lead is the list of graph sizes in my launch configuration, which starts at 8 tokens per step: a drafter step checks 8 tokens, a plain step only one. That is a guess, and not a strong one; I have not tested it.

So the runs without a drafter stay out of every conclusion below.

## With the drafter running, the flag cut a decode step from about 173 to 27 ms

The comparison that counts has both servers in the same state: same drafter, graphs captured, one flag apart.

Decode at 10k context went from 16.6 to 110.2 tok/s, 6.6 times faster. My prediction for this setup had been 40 to 80 tok/s, so I was too low.

The gain narrows with depth. At 100k the flag run decodes at 67.3 tok/s, 4.2 times the default's 15.8. That is what I would expect: with the unpacking gone, the real work of a step shows, and part of it grows with the context.

*Was the drafter just luckier in the second run?*

No. Both runs kept almost the same number of tokens per step, 2.88 and 2.95. What changed is the time each step takes, which I derive from those counters and the decode rate.

![Paired horizontal bars for 10k, 50k and 100k tokens of context. A decode step with the default backend takes about 173, 187 and 182 milliseconds, just right of a vertical line at 150 milliseconds that marks the estimated floor for unpacking all experts. With the flag a step takes about 27, 32 and 44 milliseconds.](img/F4.svg)

> **Figure 4.** Derived time per decode step. With the default backend every step sits just above the estimated unpacking floor. With the flag a step is several times shorter and grows with context.

Three requests per depth is a small sample, and the spread shows it: at 50k with the flag, single requests ranged from 76 to 111 tok/s. The dots in Figure 1 show every request, and Appendix A lists them.

## The flag slows prompt reading, so deep cold requests gain least

*So is the flag free?*

No. Prefill is 14 to 21% slower with it, at every depth I measured. I have not profiled why.

For a cold request that matters more the deeper the context is, because reading the prompt is then most of the wait. With a 256-token reply at 10k context, the whole request dropped from 17.1 s to 4.4 s.

At 100k it dropped from 43.1 s to 34.7 s. Almost all of that time is prompt reading, the part the flag makes slower.

![Stacked horizontal bars, two backends at three context depths, each split into the time to read the prompt and the time to generate 256 tokens. Totals, default backend against the flag: 17.1 and 4.4 seconds at 10k, 27.1 and 16.1 at 50k, 43.1 and 34.7 at 100k. Reading the prompt takes 0.28, 2.85 and 4.22 seconds longer with the flag.](img/F5.svg)

> **Figure 5.** Where a cold request with a 256-token reply spends its time. The flag shrinks the generation part and stretches the prompt part, so the deeper the context, the smaller the gain.

The same trade decides very short replies. The flag adds waiting time before the first token and wins it back with every token after. By my estimate it comes out ahead after about 7 generated tokens at 10k context and about 88 at 100k. Below that, the default backend is faster. Appendix C has the curves.

Keep in mind that cold prompts are the worst case. In a coding session most of the prompt is cached from the turn before and only the new part is read. I did not measure that pattern.

## My verdict that no 35B reaches 200 tok/s here fell the same day

My goal for a 35B was about 200 tok/s, roughly twice what the dense 27B gives me. It was a goal, not a limit of the card.

With the flag, the model did 110.2 tok/s at best, and I wrote in my report that no 35B candidate had a real chance of getting there on this card. Then I stopped tuning.

The arithmetic behind that, in the form I corrected later, goes like this: at about 27 ms per step, 200 tok/s takes 5.4 tokens per step, and the drafter delivers 2.95.

The verdict was wrong, and it did not survive the day. My search had missed a model in another engine's list. Radiance is a separate, native inference engine for these AMD cards, with its own model format and no vLLM inside. Its model list has Ornith 1.5, another 35B mixture-of-experts model, with an official single-card configuration (`keptn/ornith-1.5-35b-a3b-w4a8`).

On the same card and the same probe it decoded at 219.8 tok/s at 10k context and 205.0 at 50k. At 100k it fell to 174.5.

![Dot plot of nine requests of Ornith-1.5-35B-A3B on native Radiance 1.16.0 at 10k, 50k and 100k tokens of context, on an axis from 140 to 240 tokens per second. The means are 219.8, 205.0 and 174.5 tokens per second; a vertical line marks the 200 tokens per second goal.](img/F6.svg)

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

**Provenance.** Every number is measured on this machine unless the text calls it derived, estimated, my guess, or someone else's figure. Derived values are ratios, differences, step times and break-even points computed from the measured requests and server counters. The cost estimate in Appendix C is arithmetic on the model's dimensions and a press-listed bandwidth. The Ornith rates are computed from its measured times with the same client-clock definitions; that engine's own server-side decode figures are slightly higher (219.9, 205.4 and 175.2 tok/s) and are not quoted. The figures come from my charting tool, which marks every computed value (a ratio, a difference, a step time) with the word INFERRED and a dashed or hollow shape, and my own goal with CLAIMED. Those are its labels, not extra caveats.

**Memory.** VRAM was sampled once per second. The peak was 31,597 MiB with the default backend and 31,327 MiB with the flag, of 32,624. Neither server log has a GPU fault line. Chrome and an IDE were open on the same card during both runs.

The flag also changed how much context memory the server could reserve at boot: the KV cache pool grew from 305,666 to 448,702 tokens, 47% more. I have not traced why. With one sequence and a 262,000-token window both pools hold a full request, so it changed nothing in these runs; it would matter when serving several sequences. The Radiance run is tighter on memory than either: see the note on its headroom in Appendix D before you run it on a card that also drives a screen.

## Reproduce

The repository is [dp-craft/r9700](https://github.com/dp-craft/r9700). The campaign [`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`](https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly) holds the request rows of every run named here, under `results/2026-11-04-1557-35b-perf-10k-50k-100k/` (the five vLLM runs) and `results/2026-11-04-1730-ornith15-w4a8-radiance/` (Ornith). Appendix A prints every request of the three runs the story quotes, and Appendix B the exact commands and flags.

## Appendix A: every request

The two vLLM runs with the drafter. "Run" is the label the rows carry in the results files. Request 0 at 10k is the first timed request after the warm-up. Every request generated 256 tokens.

<!-- ledger: 60 -->
| Run | Request | Prompt tokens | TTFT (s) | Total (s) | Prefill (tok/s) | Decode (tok/s) |
|---|---:|---:|---:|---:|---:|---:|
| `dflash-k7-10000` | 0 | 10,158 | 1.7717 | 18.141 | 5,733.6 | 15.58 |
| `dflash-k7-10000` | 1 | 10,159 | 1.7689 | 16.706 | 5,743.0 | 17.07 |
| `dflash-k7-10000` | 2 | 10,159 | 1.7696 | 16.526 | 5,740.9 | 17.28 |
| `dflash-k7-50000` | 0 | 49,324 | 10.3398 | 25.823 | 4,770.3 | 16.47 |
| `dflash-k7-50000` | 1 | 49,324 | 10.3982 | 28.445 | 4,743.5 | 14.13 |
| `dflash-k7-50000` | 2 | 49,327 | 10.4788 | 26.918 | 4,707.3 | 15.51 |
| `dflash-k7-100000` | 0 | 97,952 | 26.6867 | 39.954 | 3,670.4 | 19.22 |
| `dflash-k7-100000` | 1 | 97,953 | 26.717 | 44.653 | 3,666.3 | 14.22 |
| `dflash-k7-100000` | 2 | 97,953 | 26.4825 | 44.588 | 3,698.8 | 14.08 |
| `dflash-unfused-10000` | 0 | 10,159 | 2.0469 | 4.288 | 4,963.1 | 113.78 |
| `dflash-unfused-10000` | 1 | 10,158 | 2.0584 | 4.459 | 4,934.9 | 106.21 |
| `dflash-unfused-10000` | 2 | 10,157 | 2.056 | 4.363 | 4,940.2 | 110.51 |
| `dflash-unfused-50000` | 0 | 49,325 | 13.205 | 15.503 | 3,735.3 | 110.97 |
| `dflash-unfused-50000` | 1 | 49,325 | 13.2668 | 16.057 | 3,717.9 | 91.39 |
| `dflash-unfused-50000` | 2 | 49,326 | 13.292 | 16.634 | 3,710.9 | 76.31 |
| `dflash-unfused-100000` | 0 | 97,953 | 30.793 | 34.963 | 3,181.0 | 61.15 |
| `dflash-unfused-100000` | 1 | 97,952 | 30.9506 | 34.583 | 3,164.8 | 70.19 |
| `dflash-unfused-100000` | 2 | 97,950 | 30.7965 | 34.415 | 3,180.6 | 70.48 |

`dflash-k7` is the default backend, `dflash-unfused` the flag. The means of these rows are the rates in the story: decode 16.6 / 15.4 / 15.8 and 110.2 / 92.9 / 67.3 tok/s, prefill 5,739 / 4,740 / 3,679 and 4,946 / 3,721 / 3,175 tok/s.

**Server counters over each whole run.** Default backend: 807 draft steps, 5,649 drafted tokens, 1,518 accepted (26.9%), so 1 + 1,518 ÷ 807 = 2.88 tokens per step. With the flag: 888 draft steps, 6,216 drafted, 1,734 accepted (27.9%), so 1 + 1,734 ÷ 888 = 2.95 tokens per step. The counters of the flag run include its smoke-test prompt.

**The Ornith run.** Prompt tokens, TTFT and total are measured; the two rate columns are computed from them with the definitions above.

<!-- ledger: 61 -->
| Run | Request | Prompt tokens | TTFT (s) | Total (s) | Prefill (tok/s) | Decode (tok/s) |
|---|---:|---:|---:|---:|---:|---:|
| `ornith15-w4a8-10000` | 0 | 10,158 | 0.775 | 1.912 | 13,107.1 | 224.27 |
| `ornith15-w4a8-10000` | 1 | 10,158 | 0.7788 | 1.906 | 13,043.1 | 226.22 |
| `ornith15-w4a8-10000` | 2 | 10,158 | 0.7797 | 2.001 | 13,028.1 | 208.79 |
| `ornith15-w4a8-50000` | 0 | 49,328 | 6.2782 | 7.472 | 7,857.0 | 213.60 |
| `ornith15-w4a8-50000` | 1 | 49,327 | 6.0287 | 7.291 | 8,182.0 | 202.01 |
| `ornith15-w4a8-50000` | 2 | 49,326 | 6.1283 | 7.408 | 8,048.9 | 199.27 |
| `ornith15-w4a8-100000` | 0 | 97,952 | 18.4916 | 19.817 | 5,297.1 | 192.39 |
| `ornith15-w4a8-100000` | 1 | 97,950 | 18.4511 | 20.067 | 5,308.6 | 157.81 |
| `ornith15-w4a8-100000` | 2 | 97,949 | 18.4936 | 19.964 | 5,296.4 | 173.42 |

Means: decode 219.8 / 205.0 / 174.5 tok/s, prefill 13,059 / 8,029 / 5,301 tok/s.

## Appendix B: configuration and commands

**Launcher.** Both vLLM runs went through the repository's `stack/serve/vllm/serve_vllm.sh` with the profile `sly-amd/qwen35-35b-a3b-mxfp4-dflash`:

```bash
env PROFILE=sly-amd/qwen35-35b-a3b-mxfp4-dflash PORT=8010 MAXLEN=262000 MAXSEQS=1 KV_DTYPE=fp8 \
    WATCHDOG_MIB=32 GPU_UTIL=0.93 CACTUS_DELTA=0 WAIT=1200 \
    stack/serve/vllm/serve_vllm.sh start
# second run, identical plus:
#   EXTRA_ARGS="--moe-backend triton_unfused"
```

**What the launcher ran,** as recorded in each run's command line on 2026-11-04. The two command lines are identical except for `--moe-backend triton_unfused` at the end of the second. Neither run set `HIP_FORCE_DEV_KERNARG` or `HSA_OVERRIDE_GFX_VERSION` (the committed profile added `HIP_FORCE_DEV_KERNARG=0` later, on 2026-11-17).

- Container: `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` @ `sha256:9744caf31e9638ec11c01b6bd6e9e61198020a8d7fb80701710caa955cf9abc8`; model and drafter mounted read-only from pinned snapshots (revisions `2e19c6576db9…` and `52cb554b4995…`); the model's own `chat_template.jinja` mounted as the chat template.
- Engine: `--max-model-len 262000`, `--max-num-seqs 1`, `--gpu-memory-utilization 0.93`, `--kv-cache-dtype fp8`, `--mamba-ssm-cache-dtype bfloat16`, `--attention-backend R4D_HYBRID`, `--max-num-batched-tokens 4096`, `--compilation-config.cudagraph_mode FULL_DECODE_ONLY`, `--compilation-config.cudagraph_capture_sizes [8,16,24,32,40,48,56,64]`, `--enable-prefix-caching`, `--no-async-scheduling`, `--reasoning-parser qwen3`, `--tool-call-parser qwen3_xml`, `--default-chat-template-kwargs {"enable_thinking": true}`, server sampling defaults `{"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0}`. Also set: `--skip-mm-profiling`, `--enable-mm-embeds`, `--limit-mm-per-prompt.image 0`, `--limit-mm-per-prompt.video 0`, `--enable-auto-tool-choice`, `--enable-force-include-usage`, `--enable-prompt-tokens-details`.
- Container runtime: `--shm-size 16g`; three persistent compile caches mounted from the host (`/root/.cache`, `/root/.triton`, `/root/.aiter`, kept per image version) with `TORCHINDUCTOR_CACHE_DIR=/root/.cache/inductor`. Left out here: host-specific plumbing (device nodes, group ids, security options, host paths).
- Drafter: `--speculative-config.method dflash`, `num_speculative_tokens 7`, `draft_sample_method probabilistic`, drafter attention backend `TRITON_ATTN`; environment `VLLM_USE_V2_MODEL_RUNNER=1`.
- Image environment: `RADIANCE_CACTUS_DELTA=0`, `RADIANCE_KV_GROUP_SIZE=2`, and the MXFP4 kernel switches for the dense layers (`RADIANCE_MXFP4=1`, `RADIANCE_MXFP4_W4A8=1`, `RADIANCE_MXFP4_W4A8_MIN_M=0`, `RADIANCE_MXFP4_DECODE_MAX_M=128`, `RADIANCE_MXFP4_SANITIZE=0`, `RADIANCE_LMHEAD_FP8=1`, `RADIANCE_LMHEAD_INT4=1`, `RADIANCE_FUSED_NORM_QUANT=1`, `RADIANCE_EMBED_INT8=1`, `RADIANCE_EMBED_BITS=4`, `RADIANCE_MXFP4_A_TILED_MIN_M=513`, `RADIANCE_MXFP4_WPERM=1`, `RADIANCE_MXFP4_WIDE_MAX_M=192`, `RADIANCE_ADAPTIVE_WIDTH=perseq`), plus `HIP_VISIBLE_DEVICES=0` and `GPU_MAX_HW_QUEUES=1`.

**Probe** (the repository's `bench/core/capture_engine.py`), once per depth, with one warm-up before the first:

```bash
python3 bench/core/capture_engine.py probe --url http://127.0.0.1:8010/v1 --model <served-name> \
  --prompt-file bench/workloads/tmp/codereview-<N>.txt --max-tokens 256 --temperature 1.0 \
  --concurrency 1 --reps 3 --warmup <1 at the first depth, else 0> --prefix-mode unique --api chat \
  --engine vllm --label <run>-<N> --timeout 1500
```

with `<N>` = 10000, 50000, 100000 and `<run>` = `dflash-k7` (default backend) or `dflash-unfused` (the flag).

**Smoke test** (both runs with the flag, with and without the drafter): "What is 17*23? Then write a one-line Python function that reverses a string.", `max_tokens` 300, temperature 0.2. Both replies hit the token limit (`finish_reason: length`) while still reasoning, so neither has a final answer. Both reasoning traces reached 391; the run with the drafter also reached `s[::-1]`.

**The Ornith run:** `stilldeadcode/radiance:1.16.0` @ `sha256:b1017ce0e615…`, the model creator's single-card configuration:

```bash
radiance --model /models/ornith-1.5-35b-a3b-w4a8.rad --host 127.0.0.1 --port 8000 \
  --tp 1 --max-num-seqs 8 --max-model-len 262144 --kv-cache-dtype fp8 \
  --num-speculative-tokens 3 --max-num-batched-tokens 2048 \
  --temp 1.0 --top-p 0.95 --top-k 20 --presence-penalty 1.5
```

Same probe, same prompt files.

## Appendix C: the cost estimate and the break-even

**What the default backend moves per step.** Arithmetic from the model's `config.json` (hidden size 2048, expert width 512, 256 experts, 40 layers). Every line is an estimate, not a profile.

| Item, per decode step | Estimate |
|---|---:|
| 16-bit bytes written by the unpacking, one layer | 1.61 GB |
| The same over 40 layers | 64.4 GB |
| Packed 4-bit weights and scales read | about 17.1 GB |
| 16-bit expert bytes read by the computation | about 14.5 GB |
| Total memory traffic | about 96 GB |
| Time at 640 GB/s, if the card ran at full efficiency | about 150 ms |
| Step time derived from the measurements at 10k | about 173 ms |

The computation line assumes the 8 tokens of a drafter step touch about 57 of the 256 experts per layer (22%), which holds if the tokens route independently. The 640 GB/s is the bandwidth the card is listed with in press coverage, not a figure I measured. A path that reads only those routed experts in their 4-bit form would move about 3.9 GB of expert weights per step instead of writing 64.4 GB first.

**Where the flag breaks even on a cold request.** The flag makes the first token arrive later and every further token arrive sooner. Assuming a constant decode rate, the two cancel at 1 + extra wait ÷ time saved per token.

| Context | Extra wait for the first token (s) | Saved per further token (ms) | Flag ahead after (tokens) |
|---|---:|---:|---:|
| 10k | 0.28 | 51 | about 7 |
| 50k | 2.85 | 54 | about 53 |
| 100k | 4.22 | 48 | about 88 |

![Three small line charts of request time against reply length from 1 to 256 tokens, one per context depth. The default backend starts slightly lower and rises steeply; the flag starts higher and rises slowly. The lines cross at about 7 tokens at 10k, 53 at 50k and 88 at 100k. Measured 256-token totals, default against flag: 17.1 and 4.4 seconds at 10k, 27.1 and 16.1 at 50k, 43.1 and 34.7 at 100k.](img/F7.svg)

> **Figure 7.** Estimated time of a cold request against reply length. The lines are computed from the mean time to first token and the mean decode rate; the dots are the measured 256-token requests. Each panel has its own time scale.

## Appendix D: excluded runs, a second checkpoint, and someone else's numbers

**Three runs without a captured decode graph.** Their boot logs say `Capturing CUDA graphs (FULL): 0it`. They are valid measurements of those servers, but they do not measure what the backend costs, so the story draws no conclusion from them.

| Run | Backend | Decode at 10k / 50k / 100k (tok/s) |
|---|---|---:|
| no drafter | default | 6.2 / 6.1 / 6.0 |
| no drafter | the flag | 8.7 / 8.6 / 9.0 |
| built-in draft head, 4 draft tokens | default | 16.8 / 14.9 / 12.5 |

**The built-in draft head with the flag, on another checkpoint.** On an MXFP4 build of Ornith 1.5 the load failed in three boots, one per backend: `triton_unfused` said `not supported for unquantized MoE`, `triton` rejected the SiLU activation, and `aiter` rejected the device. That checkpoint's draft layer is not quantised; the Qwen model's was not tried. Separately, vLLM's selection code (`oracle/mxfp4.py`) carries the comment `TRITON_UNFUSED has bug with MTP support`, the reason vLLM took the backend out of its automatic list. The open [vLLM issue 49446](https://github.com/vllm-project/vllm/issues/49446) asks for it to be tested and put back, and documents no symptom. The load errors above are not evidence for it.

**The flag on that second checkpoint, with a drafter.** The same MXFP4 build of Ornith 1.5 did load with the flag and a DFlash drafter (3 draft tokens) on the same vLLM image, and decoded at 95.2 / 71.0 / 66.5 tok/s at 10k / 50k / 100k (mean of 3 requests). It was not run on the default backend.

**A trap on the other engine: Radiance's default headroom.** Radiance's default leaves almost no VRAM for the desktop. At the sampled peak of the Ornith run 113 MiB of the card was free, and Chrome and the desktop shell crashed about 7 minutes after the probe ended, with the server idle. I blame VRAM from the timing; I could not read the crash logs, so a system-memory cause is not formally excluded. If the card also drives your screen, raise `--gpu-headroom-mib` above its default of 96. I have not measured another value.

**A community model card, for context only.** The card of `Capicua25x/Ornith-1.5-35B-A3B-MXFP4-Quark-RDNA4` reports, on two R9700s with short prompts and one client: about 22 tok/s on the emulation backend, and with `triton_unfused` 92.5 tok/s with a drafter and 60.5 tok/s without. These are the card author's figures on a different setup. It is the same pattern as mine and the only place I found the flag recommended.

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

## Corrections

None yet.

## Disclosure

I bought the card myself and have no affiliation with AMD, the vLLM project, the image maintainers or any model publisher. The measurements, the analysis and the conclusions are mine. An LLM agent drafted this text from my own measurement reports; I edited it and I own every claim in it. The data is in the repository linked under Reproduce.
