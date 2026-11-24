| context | EMULATION (default) — decode (tok/s) | triton_unfused — decode (tok/s) |
|---|--:|--:|
| 10k | 16.6 | 110.2 |
| 50k | 15.4 | 92.9 |
| 100k | 15.8 | 67.3 |

Statistic: mean of 3 rows (kind=request).

| context | EMULATION (default) — prefill (tok/s) | triton_unfused — prefill (tok/s) |
|---|--:|--:|
| 10k | 5,739 | 4,946 |
| 50k | 4,740 | 3,721 |
| 100k | 3,679 | 3,175 |

Statistic: mean of 3 rows (kind=request).

| derived / annotated | series | x | printed | provenance |
|---|---|---|---|---|
| annotation (ratio) | triton_unfused | 10k | 6.6× faster (INFERRED, ratio of means) | INFERRED |
| annotation (ratio) | triton_unfused | 50k | 6.0× faster (INFERRED, ratio of means) | INFERRED |
| annotation (ratio) | triton_unfused | 100k | 4.2× faster (INFERRED, ratio of means) | INFERRED |
| annotation (pct_change) | triton_unfused | 10k | −13.8% (INFERRED) | INFERRED |
| annotation (pct_change) | triton_unfused | 50k | −21.5% (INFERRED) | INFERRED |
| annotation (pct_change) | triton_unfused | 100k | −13.7% (INFERRED) | INFERRED |
