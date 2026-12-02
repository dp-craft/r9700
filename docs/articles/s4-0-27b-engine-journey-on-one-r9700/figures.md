# Figure manifest — Dense 27B Engine Journey (July–November 2026)

Every figure below matches a `FIGURE F<n>` marker in `article.md`. None is drawn yet because `bench/core/figures.py` currently supports only single-pair/crossing primitives (`paired_bars`, `dumbbell_pair`, `dot_strip`, `stacked_split`, `crossing`) and lacks multi-panel, log-x power-law curve, and cross-campaign composite renderers. Existing `report.py` charts in the source campaigns are not reused because they omit provenance/uncertainty labels and fail single-panel width/annotation rules.

---

## F1 — July `llama.cpp` Vulkan `b9950` substrate tradeoffs (`Qwen3.6-27B`)

- **Status:** `gap` (`NEW: multi-panel depth prefill slope + discrete cold/warm/MTP tradeoff bars from one JSONL`)
- **Sources:**
  - `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl`
  - `docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md`
- **Form:** 2-panel landscape (`1600×900` px): left panel `log-x` prefill throughput across `8K / 32K / 64K` (`830.8 / 756.3 / 666.1` tok/s `f16` KV vs `666.9 / 539.0` tok/s `q8_0` KV with `-11.8%` / `-19.1%` `INFERRED` drop callouts against the `-5%` rule line); right panel grouped comparison at `32K` showing TTFT (`42.66` s cold vs `3.12` s warm, `13.7×` `INFERRED`) and same-file `MTP-1` vs `AR` (`MTP=0`): decode `27.8 → 55.2` tok/s (`2.0×` `INFERRED`), prefill `756.3 → 716.7` tok/s (`-5.2%` `INFERRED`), peak VRAM `21,484 → 22,949` MiB (`+1,465` MiB `INFERRED`).
- **Title:** `llama.cpp Vulkan b9950 on Qwen3.6-27B holds 32K–64K prefill with f16 KV; q8_0 KV breaks the -5% rule`
- **Annotations:** Hardware `AMD Radeon AI PRO R9700 (gfx1201, 32,624 MiB)`, `ctx 65,536`, `-ub 2048 -b 4096 -fa on`, `n=3` cold / `n=4` warm (`2026-07-13`). Mark computed ratios and deltas (`2.0×`, `13.7×`, `-11.8%`, `-19.1%`, `-5.2%`, `+1,465` MiB) `INFERRED`.
- **Phone / feed variant:** Stack panels vertically (`1080×1350` px) with `16` pt minimum labels.
- **Alt text:** Two-panel chart of July 2026 llama.cpp Vulkan b9950 on Qwen3.6-27B on one R9700: f16 KV prefill declines gently from 830.8 to 756.3 to 666.1 tok/s across 8K to 64K while q8_0 KV loses 11.8% at 32K and 19.1% at 64K; at 32K warm prefix reuse cuts TTFT 13.7x from 42.66 to 3.12 seconds and same-file MTP doubles decode from 27.8 to 55.2 tok/s for 1,465 MiB additional VRAM.
- **Misreading risks:** Never extrapolate `8K–64K` prefill linearly to `133K` without noting GTT spilling (`1,551–2,841` MiB); keep `Qwen3.6-27B` explicitly labeled in the subtitle so readers do not merge July runs with `Qwen3.8-27B`.

---

## F2 — September depth curves on `Qwen3.8-27B`: `hipfire` prefill cliff vs `vllm-radiance 0.9.3` flat decode

- **Status:** `gap` (`NEW: dual-panel multi-campaign log-x depth curves with power-law fit lines, INFERRED extrapolation band, and crossing-point callout`)
- **Sources:**
  - `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md`
  - `campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation/README.md`
  - `campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/2026-09-12-1943-vllm-bigwindow-depthcurve/summary.txt`
  - `campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/2026-09-12-1943-vllm-bigwindow-depthcurve/llamacpp-200k/results.jsonl`
  - `campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/2026-09-12-1943-vllm-bigwindow-depthcurve/radiance-ctx114688-mtp3-kvauto/results.jsonl`
  - `docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md`
- **Form:** 2-panel `log-x` plot (`1600×900` px): left panel `18K–73K` (`ROCm 10.0`, `n=5` med) prefill showing `llama.cpp f16` (`901 → 594`, power-law exponent `-0.294`), `llama.cpp q8_0` (`853 → 424`, exponent `-0.499`), `hipfire flash_prefill=1` (`DFlash` active, `469 → 146.7`, exponent `-0.797`), and `hipfire default` (`469 → 80.5`, exponent `-1.324`, vertical dashed line at `32,768` fallback threshold); right panel `8K / 20K / 40K / 98K` (`n=3`) decode showing September `llama.cpp b10909 Q4_K_XL q8_0 MTP` (`67.40 / 57.43 / 49.48 / 35.43`, exponent `-0.257`) crossing `vllm-radiance 0.9.3 Phase B INT4 auto (BF16) KV MTP-3` (`42.11 / 43.43 / 50.56 / 44.32`, exponent `+0.035`) at `40K` (`50.56 vs 49.48` tok/s, with `+60%` at `8K` vs `+25%` at `98K` `INFERRED` endpoint callouts).
- **Title:** `September Qwen3.8-27B curves: hipfire falls off a 32K prefill cliff while vllm-radiance 0.9.3 holds flat decode to 98K`
- **Annotations:** Note deployment-level difference in right panel (`INT4` `auto` `BF16` KV `ctx 114,688` vs September `llama.cpp b10909 Q4_K_XL q8_0` KV `ctx 200K`); omit `ROCm 7.13` short-prompt numbers and quarantined `ROCM_ATTN` runs; tag any `164K` tick mark clearly `INFERRED (2.2× beyond 73K)`.
- **Phone / feed variant:** Render right panel alone (`F2p`, `1080×1080` px) or stack panels (`1080×1350` px).
- **Alt text:** Dual log-x depth plot for Qwen3.8-27B in September 2026: on prefill from 18K to 73K, hipfire drops from 469 to 80.5 tok/s default or 146.7 tok/s with flash_prefill=1 against llama.cpp f16 at 901 to 594 tok/s; on decode across 8K, 20K, 40K, and 98K, llama.cpp b10909 slows from 67.40 to 35.43 tok/s while vllm-radiance 0.9.3 auto BF16 KV holds flat from 42.11 to 44.32 tok/s, crossing at 40K (50.56 vs 49.48 tok/s).
- **Misreading risks:** Must show the `32,768`-token dispatch cliff explicitly; must label left (`18K–73K`) and right (`8K–98K`) x-axes honestly with `log-x` spacing (iron rule 16).

---

## F3 — October `Sly vLLM 1.9.1` (`262K` ctx, `δ 0`), `10K` condition spread, and Cactus `δ 0.5` loop reversal

- **Status:** `gap` (`NEW: composite log-x DFlash2 vs MTP depth curve + condition-reconciled 10K strip + agentic wall-time dumbbell`)
- **Sources:**
  - `campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth/results/results.jsonl`
  - `campaigns/perf/2026-10-30-2240-vllm-redhat-sly191-d0-mtp-depth/results/results.jsonl`
  - `campaigns/perf/2026-10-30-0840-vllm-redhat-sly-dflash-depth/results/results.jsonl`
  - `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1740-27b-sly-baseline/sly-27b-dflash/results.jsonl`
  - `docs/findings/vllm/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth.md`
  - `docs/findings/radiance/2026-10-30-0900-vllm-redhat-mxfp4-depth-transposed.md`
  - `docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md`
  - `docs/findings/agentic/2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops.md`
- **Form:** 3-panel composite (`1600×900` px):
  - Panel A (`log-x` `10K–145K`): `Sly 1.9.1` (`RedHatAI MXFP4`, `fp8` KV, `CACTUS_DELTA=0` / `RADIANCE_CACTUS_DELTA=0`, `ctx 262,000`, `n=2`, temp `0.2`) `DFlash2 k=7` (`100.2 / 73.9 / 93.9 / 80.5` tok/s decode; `3,236 → 2,125` tok/s prefill; `27.15 → 22.53` verify steps/s, `36.8 → 44.4` ms/step, step-rate exponent `-0.068` `INFERRED`) vs `MTP k=4` (`62.8 / 73.7 / 73.0 / 68.0` tok/s).
  - Panel B (horizontal labeled points at `10K`): exact three reconciled conditions — `122.3` (`1.8.1`, `δ 0.5`, `ctx 110K`, `froggeric-v22.5`, slower of `n=2`), `100.2` (`1.9.1`, `δ 0`, `ctx 262K`, `v22.5-sly2`, temp `0.2`, `n=2`), `86.9` (`1.9.1`, `δ 0`, `ctx 262K`, `dp-sharp`, temp `1.0`, `n=3`).
  - Panel C (paired dumbbell): multi-turn blind code-review session (`n=1`, `sharp` template, `δ 0.5` + fade/cap vs `δ 0`) showing `92.0 vs 55.8` tok/s (`+65%` `INFERRED`) flipping to `5,337 vs 2,182` s wall (`2.4×` `INFERRED`), `491,925 vs 120,001` tokens (`4.1×` `INFERRED`, `49%` `INFERRED` in loops), `16/38 vs 21/38` score.
- **Title:** `Sly 1.9.1 DFlash2 sustains 80.5 tok/s at 145K (δ 0), while δ 0.5 loops stretch agentic wall time 2.4×`
- **Annotations:** `HIP_FORCE_DEV_KERNARG=0` fixed bit-44 faults on `Sly 1.6.0` (`3/3` clean boots on `kernel 7.0.0-34-generic`); `Sly 1.9.1` ran on `kernel 7.0.0-38-generic` without that flag (`0` documented faults before defensive restoration on `2026-11-17`). Tag blind code-review `n=1` and all computed deltas `INFERRED`.
- **Phone / feed variant (`F3p`):** Panel A extended back with September `llama.cpp b10909` (`Qwen3.8-27B-UD-Q4_K_XL`, `q8_0` KV, `8K–98K`) and September `vllm-radiance 0.9.3` (`auto` KV, `8K–98K`) on a shared `log-x` axis (`1080×1080` px) — matching the intended LinkedIn feed chart noted in `post.md`.
- **Alt text:** Three-panel October 2026 Sly vLLM 1.9.1 summary on RedHatAI Qwen3.8-27B-MXFP4: DFlash2 k=7 decodes 100.2 to 80.5 tok/s across 10K to 145K ahead of MTP k=4 at 62.8 to 68.0 tok/s; three 10K decode figures (122.3, 100.2, 86.9 tok/s) differ by Cactus delta, context budget, template, temperature, and sample count; and Cactus delta 0.5 runs 65% faster per token yet takes 2.4x longer wall time (5,337 versus 2,182 seconds) due to repetition loops.
- **Misreading risks:** Never aggregate `122.3`, `100.2`, and `86.9` as error bars around one condition; keep `n=1` explicitly marked on the blind code-review panel.

---

## F4 — November `Qwen3.8-27B` KLD fidelity ladder and `n=1` capped-clock upgrade gate

- **Status:** `gap` (`NEW: log-scale horizontal KLD dot strip paired with n=1 capped-clock VRAM/prefill/decode delta bars`)
- **Sources:**
  - `docs/findings/quality/2026-11-09-1825-27b-arms-kld.md`
  - `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/appendix.md`
  - `campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/results/results.jsonl`
  - `campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/results/residency.jsonl`
  - `docs/findings/vllm/2026-11-27-1417-sly-radiance-upgrade-27b-inkling.md`
- **Form:** 2-panel landscape (`1600×900` px): left panel horizontal KLD strip vs `Q8_0` (`0.0045` `UD-Q6_K`, `0.0079` `IQ4R-L-V4` on `Radiance 1.17.0` `fp8` KV, `0.0164` `UD-Q4_K_XL`, `0.056–0.066` cluster across all `6` `MXFP4` arms, `0.089` `heretic`); right panel `n=1` capped-clock (`2350` MHz GFX / `875` MHz MEM) serving VRAM & throughput comparison for `Sly 1.9.1 → 1.14.1` (`31,425 → 29,044` MiB, `8K` cold `3,351 → 3,382` pf / `86.6 → 91.1` dec, `10.7K` cold turn 0 `3,262 → 3,337` pf / `60.7 → 58.8` dec) and `Radiance 1.17.0 → 2.3.0` (`32,188 → 31,872` MiB, `8K` cold `2,739 → 2,751` pf / `49.1 → 52.4` dec, `10.4K` cold turn 0 `2,614 → 2,256` pf / `81.3 → 72.3` dec).
- **Title:** `MXFP4 trades 7.1×–8.3× higher KLD (INFERRED) than IQ4R-L-V4 for faster prefill; Sly 1.14.1 saves 2,381 MiB VRAM (INFERRED, n=1 smoke)`
- **Annotations:** High-contrast warning badge on right panel: `n=1 smoke, owner-capped clocks (2350/875 MHz); Radiance 2.3.0 forces i8 KV (KLD pending); Sly 1.15.1 untested on 27B`; note `Radiance 2.3.0` leads `Sly 1.14.1` on `~10.5K` cold turn-0 decode (`72.3 vs 58.8` tok/s, `-18.7%` `INFERRED` for `Sly`) while `Sly` leads `8K` cold decode (`91.1 vs 52.4`, `+73.8%` `INFERRED`). Mark `7.1×–8.3×`, `3.4×–4.0×`, `-2,381` MiB, `-316` MiB, `-13.7%`, `+22.9%`, `+47.9%`, `+73.8%`, `-18.7%` `INFERRED`.
- **Phone / feed variant:** Split into two square cards (`1080×1080` px) so the `n=1` caveat banner cannot clip.
- **Alt text:** Two-panel November 2026 Qwen3.8-27B chart: left panel shows KL divergence vs Q8_0 from 0.0045 (UD-Q6_K) and 0.0079 (IQ4R-L-V4) to 0.0164 (UD-Q4_K_XL), 0.056-0.066 across six MXFP4 arms, and 0.089 (heretic); right panel shows n=1 capped-clock upgrade smoke where Sly 1.14.1 drops serving VRAM by 2,381 MiB to 29,044 MiB and Radiance 2.3.0 drops 10.4K cold turn-0 prefill 13.7% to 2,256 tok/s while decoding faster than Sly on that turn (72.3 versus 58.8 tok/s).
- **Misreading risks:** Readers must not treat `n=1` capped-clock prefill (`3,382` vs `2,751` tok/s) as an unconditional multi-run sweep or attribute `0.0079` KLD to `Radiance 2.3.0` `i8` KV without noting `1.17.0` `fp8` KV provenance.
