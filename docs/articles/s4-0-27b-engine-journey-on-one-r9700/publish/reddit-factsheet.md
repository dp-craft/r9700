# r/LocalLLaMA fact sheet: S4.0 (version 3). Data only, not a post

r/LocalLLaMA does not allow posts that are completely or mainly written by an LLM; light polish is allowed only on a
text the author drafted, and has to be disclosed. So this file holds no prose to paste. I write the post myself and
take the table and the numbers from here, so nothing gets misquoted.

## 1. Paste-ready setup and results table

**Setup:** one AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB, 32,624 MiB reported), the desktop session on the same card, Ryzen 5 3600, 31 GB RAM · one request at a time, cold prompts with a unique prefix, a code-review task padded to the target size, 256-token replies (the Radiance row: 512) · pp = prompt tokens ÷ time to first token (the September llama.cpp row: the server's own prompt timing) · tg = generation rate after the first token · 210 W power cap from September on.

| Month | Model, weights | Engine, settings | Prompt | n | pp (tok/s) | tg (tok/s) |
|---|---|---|---|---:|---:|---:|
| July | Qwen3.6-27B Q4_K_M | llama.cpp b9950 Vulkan, f16 KV, no draft head | 32K | 3 | 756 | 27.8 |
| July | Qwen3.6-27B Q4_K_M | llama.cpp b9950 Vulkan, f16 KV, built-in draft head | 32K | 3 | 717 | 55.2 |
| Sept | Qwen3.8-27B UD-Q4_K_XL | llama.cpp b10909 Vulkan, q8_0 KV, draft head, window 200,000 | 98K | 3 | 637 | 35.4 |
| Sept | Qwen3.8-27B INT4 (RedHatAI) | vllm-radiance 0.9.3, draft head with 3 tokens, window 114,688 | 98K | 3 | 661.8 | 44.3 |
| Oct 30 | Qwen3.8-27B MXFP4 (RedHatAI) | Sly vLLM 1.9.1, fp8 KV, no drafter, window 110,000 | 98K | 2 | 2,426.4 | 19.1 |
| Oct 30 | Qwen3.8-27B MXFP4 (RedHatAI) | Sly vLLM 1.9.1, fp8 KV, DFlash2 drafter (7 tokens), stock acceptance, window 262,000 | 98K | 2 | 2,416 | 93.9 |
| Oct 30 | same | same | 145K | 2 | 2,125 | 80.5 |
| Nov | Qwen3.8-27B IQ4R-L-V4 (`.rad`) | native Radiance 1.17.0, drafter in the file, fp8 KV, window 260,000 for two sequences | 98K | 2 | 1,867 | 74.5 |

Weights, engine, KV type and drafter differ between rows; only the September llama.cpp row and the October 98K drafter
row ran the same request shape on the same model (whole request 165.8 s against 43.3 s). The Radiance row is a pilot
inside the fidelity run, with a different probe.

## 2. Number inventory (each from the article's ledger, `sources.md`)

**The headline**
- **End state:** 80.5 tok/s decode and 2,125 tok/s prompt reading at 145,120 prompt tokens (say "about 80" and "about 2,100" in prose). Start: 28 tok/s decode at 32K in July (27.79). Never write "28 to 80" as a gain without saying the model, engine, format and drafter all changed.
- **Three ways to pair start and end:** first day (no draft head) 27.8 → 80.5 tok/s, 756 → 2,125 pp, 32K → 145K; best July decode (draft head) 55.2 → 80.5, 717 → 2,125, still at about 4.5 times the depth; same model, same 98K prompt, September → October 35.4 → 93.9 tg, 637 → 2,416 pp, 165.8 → 43.3 s per request. Only the third is a same-shape comparison: about 3.8 times prompt reading and 2.6 times decode.

**What paid**
- **Drafter (stock acceptance, Sly 1.9.1):** 19.0 / 19.5 / 19.1 tok/s without, 100.2 / 73.9 / 93.9 with, at 10K / 50K / 98K: 5.3, 3.8 and 4.9 times. Prefill within 2%. The no-drafter server had a 110,000 window.
- **Drafter spread:** two identical 10K requests decoded at 91 and 109 tok/s (a fifth apart). Accepted tokens per step 3.69 / 2.87 / 3.98 / 3.57 at 10K / 50K / 98K / 145K: the 50K dip is acceptance, not depth.
- **8-bit matrix path (my reading, not separated from the weight format):** Sly runs the MXFP4 weights on the card's fp8 matrix units with fp8 activations; the card has no FP4 matrix units. First Sly run, no drafter: about 2,900 pp at 8K and 1,500 at 136K.
- **Built-in draft head instead of the drafter (Oct 30):** tg 62.8 / 73.7 / 73.0 / 68.0, pp 2,964 → 2,017. The drafter won decode at three of four depths, tied at 50K.

**Depth changes the answer**
- **vllm-radiance vs llama.cpp decode:** 42.1 vs 67.4 at 8K; 44.3 vs 35.4 at 98K; the curves cross near 38K (interpolated). Fitted exponents on four depths: llama.cpp −0.25 (R² 0.96), vllm-radiance 0.03 (R² 0.21). Different weights, KV type and window: two deployments, not two engines.
- **8-bit KV in llama.cpp (July, Qwen3.6):** pp 756 → 667 at 32K and 666 → 539 at 64K, 11.8% and 19.1% slower; about 2 GiB of VRAM saved; decode 2 to 3% higher.
- **hipfire vs llama.cpp pp, 18K → 73K (September, report tables):** llama.cpp f16 KV 901 → 594, q8_0 KV 853 → 424, hipfire with the two overrides 469 → 146.7, hipfire defaults 469 → 80.5. Exponents −0.29, −0.50, −0.80, −1.32 over four depths; the hipfire drop is a step at its 32,768-token kernel ceiling, so not a rate law.

**What lost**
- **hipfire 0.3.0-beta:** pp cliff past 32,768 tokens; one conversation cached at a time (two agents taking turns: 52 s per turn, same as cold); 7 of 19 boots without a draft head hung on a GPU memory fault while `/health` answered `ok`.
- **Stock vLLM 0.29.0, Triton attention, 32K prompt:** 14 tok/s tg, 222 tok/s pp, about 292 s per request with a 2,048-token reply; llama.cpp about 110 s on the same shape (indicative, different tool and weight file). The default attention backend was unusable at depth (its fast kernel needs head size 128; this model has 256).

**What I got wrong (blind code review, one run each, Sly 1.9.1)**
- **Relaxed acceptance (`RADIANCE_CACTUS_DELTA=0.5`) vs stock (0):** 92.0 vs 55.8 tok/s; 5,337 vs 2,182 s; 491,925 vs 120,001 tokens; 49% vs 0% inside loops; score 16 vs 21 of 38. Say "65% faster per token, 2.4 times as long".
- **Real task vs probe:** the review decoded at 55.8 under stock acceptance, below the 74 to 100 of the short probes; acceptance was similar (3.38 per step); cause not measured.

**The fault**
- **Sly 1.6.0:** `HSA_STATUS_ERROR_MEMORY_FAULT` on about 12 of 21 boots on the first real agent request; address = a weight pointer with bit 44 cleared. `HIP_FORCE_DEV_KERNARG=0`: 3 of 3 clean boots plus one through the model switcher, kernel 7.0.0-34, same speed. Later images did not fault without it; cause of that unknown.

**Fidelity (KL divergence against Q8_0, 128 prompts, none longer than 4.7K tokens)**
- **Values:** IQ4R-L-V4 on Radiance 0.0079; UD-Q6_K 0.0045; UD-Q4_K_XL 0.0164; six MXFP4 runs 0.0562 to 0.0662. MXFP4 is 7 to 8 times further out (7.1 and 8.3). Top-token agreement 98.7% vs 95.3 to 96.1%.
- **Not resolved:** MXFP4 on Radiance vs on Sly (−0.0032, interval −0.0131 to +0.0076); drafter on vs off (+0.0031, interval −0.0002 to +0.0065).
- **Speed price of the faithful file at 98K:** 74.5 vs 93.9 tok/s tg, 1,867 vs 2,416 pp: roughly a fifth, from a pilot with a different probe.

**Memory**
- **Oct 30 drafter run:** peak 31,797 of 32,624 MiB, about 0.8 GiB free, desktop on the card.
- **July 133K coding test:** host spill 1.5 to 2.8 GiB across all 14 configurations, no swap.
- **Sly 1.14.1 vs 1.9.1 (November, n=1, capped clocks):** about 2.3 GiB less VRAM while serving, pp 1 to 2% faster; decode at depth not measured.

**Do not claim**
- A task-quality ranking of the formats (KL is closeness on short prompts, not a coding score).
- Anything past 145K on the final setup, or a depth curve for Radiance (one point at 98K).
- More than one request at a time (I run two sequences daily; that load is not in the numbers).
- That `HIP_FORCE_DEV_KERNARG=0` is required on current images (thin proof: four boots, one kernel version; the Oct 30 runs ran without it).
- The 28 → 80 gain as a like-for-like speed-up; "up to N times" for the drafter (always the pair and the depth).
- Version 2 of this sheet printed other October prefill values; use only the table above (3,236 at 10K, 2,797 at 50K). The decode crossing is "near 38K" (interpolated between the measured points; my report says "near 40k"), not "at 40K".

## 3. Subreddit checklist

- Write the post in my own words; disclose any polish I accept on my draft.
- Say once: self-purchased card, no affiliation with AMD or any project or image maintainer.
- Keep self-promotion within the 1-in-10 norm; this is one post with one link to the canonical article.
- Title: plain and factual, with the condition ("one R9700, 145K tokens, one request at a time"), no "up to", no capitals or exclamation marks.
- Every ratio with both absolutes and the depth; pp and tg in separate columns; n in the table.
- Put the fidelity caveat in the body, not only in a comment.
- Links: canonical article `https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/`, data `https://github.com/dp-craft/r9700`.
