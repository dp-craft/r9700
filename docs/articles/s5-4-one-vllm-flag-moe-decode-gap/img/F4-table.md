| context | EMULATION (default) — time per decode step (ms) | triton_unfused — time per decode step (ms) |
|---|--:|--:|
| 10k | ~173 | ~27 |
| 50k | ~187 | ~32 |
| 100k | ~182 | ~44 |

Statistic: INFERRED: 1000 × 2.881 (INFERRED, tokens per step 1 + 1,518 accepted / 807 drafts (MEASURED counters, RUN/dflash-k7/spec.txt)) / mean of 3 rows of `decode_tok_s` (15.37) (kind=request); INFERRED: 1000 × 2.881 (INFERRED, tokens per step 1 + 1,518 accepted / 807 drafts (MEASURED counters, RUN/dflash-k7/spec.txt)) / mean of 3 rows of `decode_tok_s` (15.84) (kind=request); INFERRED: 1000 × 2.881 (INFERRED, tokens per step 1 + 1,518 accepted / 807 drafts (MEASURED counters, RUN/dflash-k7/spec.txt)) / mean of 3 rows of `decode_tok_s` (16.6433) (kind=request); INFERRED: 1000 × 2.953 (INFERRED, tokens per step 1 + 1,734 accepted / 888 drafts (MEASURED counters, RUN/dflash-unfused/spec.txt)) / mean of 3 rows of `decode_tok_s` (110.167) (kind=request); INFERRED: 1000 × 2.953 (INFERRED, tokens per step 1 + 1,734 accepted / 888 drafts (MEASURED counters, RUN/dflash-unfused/spec.txt)) / mean of 3 rows of `decode_tok_s` (67.2733) (kind=request); INFERRED: 1000 × 2.953 (INFERRED, tokens per step 1 + 1,734 accepted / 888 drafts (MEASURED counters, RUN/dflash-unfused/spec.txt)) / mean of 3 rows of `decode_tok_s` (92.89) (kind=request).
