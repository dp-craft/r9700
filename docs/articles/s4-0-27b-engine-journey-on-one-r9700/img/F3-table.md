| context | 16-bit KV (f16) — prefill (tok/s) | 8-bit KV (q8_0) — prefill (tok/s) |
|---|--:|--:|
| 32K | 756 | 667 |
| 64K | 666 | 539 |

Statistic: mean of 3 rows (kind=request).

| derived / annotated | series | x | printed | provenance |
|---|---|---|---|---|
| annotation (pct_change) | 8-bit KV (q8_0) | 32K | −11.8% (derived) | derived |
| annotation (pct_change) | 8-bit KV (q8_0) | 64K | −19.1% (derived) | derived |
