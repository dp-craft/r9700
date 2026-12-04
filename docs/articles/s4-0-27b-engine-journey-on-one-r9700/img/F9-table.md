| run | KL — KL divergence, nats per token |
|---|--:|
| Q8_0 repeat (noise floor) | 0.0018 (0.0007–0.0033) |
| UD-Q6_K, llama.cpp | 0.0045 (0.0030–0.0063) |
| IQ4R-L-V4, Radiance 1.17 | 0.0079 (0.0055–0.0107) |
| UD-Q4_K_XL, llama.cpp | 0.0164 (0.0095–0.0251) |
| UD-Q4_K_XL, 16-bit KV | 0.0172 (0.0098–0.0266) |
| MXFP4 RedHat, full head | 0.0562 (0.0389–0.0757) |
| MXFP4 Quark, Radiance 1.17 | 0.0575 (0.0424–0.0745) |
| MXFP4 Quark, Radiance 1.11 | 0.0598 (0.0430–0.0791) |
| MXFP4 RedHat, no drafter | 0.0607 (0.0433–0.0803) |
| MXFP4 RedHat, drafter | 0.0638 (0.0461–0.0839) |
| MXFP4 RedHat, Sly 1.8.1 | 0.0662 (0.0476–0.0878) |

Statistic: mean of 1 rows; interval `ci95_nats.0`–`ci95_nats.1` of the row (kind=kld_forced).
