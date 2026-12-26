# Changes in material error as the jointly wet area shrinks

The [protocol](Cohort.md) defines A as the 119 jointly wet sites at 8 s and B as the 56 still jointly wet at 10 s. Positive values mean larger error. The total compares the two changing sets. Each time column compares the same sites at both times. Add the membership column immediately to its right to recover the total, up to rounding.

| Method | Channel | Total | Time on B | Membership at 8 s | Time on A | Membership at 10 s |
|---|---|---:|---:|---:|---:|---:|
| neural | roughness | +0.000006779488 | -0.000048549514 | +0.000055329001 | -0.000021890091 | +0.000028669578 |
| neural | normal | +0.000017854055 | -0.000102986997 | +0.000120841052 | -0.000047801573 | +0.000065655628 |
| table | roughness | +0.000000539893 | -0.000009015073 | +0.000009554966 | -0.000005329256 | +0.000005869150 |
| table | normal | +0.000037263644 | -0.000073973611 | +0.000111237255 | -0.000062620917 | +0.000099884561 |
| frozen | roughness | +0.000130258555 | -0.003355720102 | +0.003485978656 | -0.000731308188 | +0.000861566742 |
| frozen | normal | -0.000066111111 | -0.001489371991 | +0.001423260880 | -0.000437431498 | +0.000371320387 |
| base | roughness | +0.002499301749 | -0.000831768462 | +0.003331070211 | -0.000927511380 | +0.003426813128 |
| base | normal | +0.002545647868 | +0.000346544008 | +0.002199103860 | +0.000276452924 | +0.002269194944 |
| omitted | roughness | +0.017743144706 | -0.003355720102 | +0.021098864808 | -0.002615506504 | +0.020358651210 |
| omitted | normal | +0.002545647868 | +0.000346544008 | +0.002199103860 | +0.000276452924 | +0.002269194944 |

## Does the fixed set change the direction?

| Method | Channel | Changing set | Fixed B | Fixed A |
|---|---|---|---|---|
| neural | roughness | up | down | down |
| neural | normal | up | down | down |
| table | roughness | up | down | down |
| table | normal | up | down | down |
| frozen | roughness | up | down | down |
| frozen | normal | down | down | down |
| base | roughness | up | down | down |
| base | normal | up | up | up |
| omitted | roughness | up | down | down |
| omitted | normal | up | up | up |

These are signed changes in error under a synthetic film law. The two decompositions describe the same observations. Neither establishes causality. No jointly wet sites remain at 12 s, so the comparison stops at 10 s.

Run `python contact/cohort_score.py` to regenerate both tables.
