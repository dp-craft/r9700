| conversation depth (tokens) | llama.cpp, 16-bit KV — prefill (tok/s) | llama.cpp, 8-bit KV — prefill (tok/s) | hipfire, two overrides — prefill (tok/s) | hipfire, defaults — prefill (tok/s) |
|---|--:|--:|--:|--:|
| 18K | 901 | 853 | 468.6 | 469 |
| 37K | — | — | 326.4 | 260.5 |
| 55K | — | — | 231.6 | 108.7 |
| 73K | 594 | 424 | 146.7 | 80.5 |

Statistic: as printed in the report table (27B prefill, tok/s=default); as printed in the report table (27B prefill, tok/s=with both flags); as printed in the report table (arm=llama.cpp f16 KV); as printed in the report table (arm=llama.cpp q8_0 KV).
