| prompt size (tokens) | drafter model (DFlash2) — prefill (prompt reading) (tok/s) | built-in draft head (MTP) — prefill (prompt reading) (tok/s) |
|---|--:|--:|
| 10K | 3,236 | 2,964 |
| 50K | 2,797 | 2,664 |
| 100K | 2,416 | 2,270 |
| 150K | 2,125 | 2,017 |

Statistic: mean of 2 rows (kind=request).

| prompt size (tokens) | drafter model (DFlash2) — decode (tok/s) | built-in draft head (MTP) — decode (tok/s) |
|---|--:|--:|
| 10K | 100.2 | 62.8 |
| 50K | 73.9 | 73.7 |
| 100K | 93.9 | 73.0 |
| 150K | 80.5 | 68.0 |

Statistic: mean of 2 rows (kind=request).

| derived / annotated | series | x | printed | provenance |
|---|---|---|---|---|
| fit (power_law exponent) | drafter model (DFlash2) | 150K | −0.15 | derived |
| fit (power_law R²) | drafter model (DFlash2) | 150K | 0.92 | derived |
