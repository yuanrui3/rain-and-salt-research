# Eleven contact records contain five distinct contrast series

[Retrospective plan](ContactRateMultiplicityPlan.md) · [Counts and minimum rates](contact-rate-multiplicity.txt) · [Witnesses](contact_rate_multiplicity.py)

Seven named cases share exactly the same ample hit minus miss series. At 40 µm/s with continuous calibration drifting by at most 1 µm/s, the original count was [90 inconsistent conditions out of 121](ContactRate.md). Giving each distinct series equal weight instead leaves **30 out of 55**. One of the 44 previously ambiguous conditions becomes definite, 20 become inconsistent and 23 remain ambiguous. The calculation uses synthetic series with eleven residual allowances each. Neither weighting represents a sample of real contacts.

## Why exactly 30?

The three distinct series with an 80 µm step after release each contradict the 40 µm/s limit at ten of the eleven allowances. For any one-second step with observed magnitude J, the two residuals together can account for at most 4r µm. The offset can account for at most 1 µm, and at r = 10 the offset cap is zero. This gives the following sharp lower limits for integer r from 0 to 10.

| Series | Number of series | Minimum K in µm/s |
| --- | ---: | --- |
| Zero | 1 | 0 |
| Threshold | 1 | max(0, 19 − 4r) |
| Step of 80 µm | 3 | max(40, 79 − 4r) |

For the 80 µm series, from second 4 onward use an offset of one at each high reading when r < 10, zero otherwise. Move each corrected high reading down by 2r and each low reading up by 2r. For the threshold case, the two readings at seconds 4 and 5 are +10 and −10. Below r = 5 use an offset of one at second 4 only and move both corrected readings toward zero by 2r. At larger allowances use zero response and offset from second 4 onward. Keep all earlier responses equal to their readings with zero offset. These paths attain the bounds. The calculation checks the baseline, every reading, both rates and the full grid.
