# A melt can erase a signal that becomes visible again after cooling

Two depths only 0.00000002 mm apart in the synthetic cell produced **54 levels of frost separation** after a warm hour followed by a cold hour. Their coverage and frost bytes agreed at the start and at the weather change. Reducing the initial separation did not reduce the final gap. This is a discontinuity in the model's reset rule. The tiny depth difference is a mathematical probe, with no claim about measurable natural ice.

Start with rime one on both sides of 1 mm. The heating rates below are in mm ice equivalent per hour. Cooling is always 2 mm/h. For each rate the results hold at all seven tested offsets from 0.01 down to 0.00000001 mm. The five smallest offsets had equal starting bytes. All seven pairs had equal switch bytes.

| Heating | At the end of heating | Final frost bytes, shallow / deep | Peak roughness gap, neural / analytic | Peak normal component gap, neural / analytic |
|---|---|---|---|---|
| 0.98 | Both stayed frozen | 54 / 54 | 0 / 0 | 0 / 0 |
| 1 | Only the deeper stayed frozen | 0 / 54 | 29 / 30 | 4 / 4 |
| 1.02 | Both melted | 0 / 0 | 0 / 0 | 0 / 0 |

Final coverage was 255 throughout. Maximum unrounded normal angles at the split were 1.60219° and 1.64327° across the four phases and 16 centres. The [scalar audit](test_patch_reset.py) includes liquid warming and refreezing time, plus independent wave tables and cross-product angles.

## The one-sided limit

With heating at 1 mm/h the shallower branch melts, loses all rime and refreezes clean. The deeper one retains exp(−k) at the switch, where k = 0.23 + 0.12 × 7.81553398 per hour. Both finish above the 1.6 mm saturation depth. As the initial offset tends to zero from above, the unrounded frost gap remains 216.75 exp(−k−0.23) ≈ 53.56418. It rounds to 54 against zero. Any common point prediction from the identical starting bytes incurs at least 27 levels of worst-case error on these pairs.

One call and 60 calls per hour gave the same paired results. At exactly 1 mm the computed switch heat was zero in one call and about +1.39 × 10⁻¹⁵ mm in 60 calls. Both cleared rime here. The conclusion relies on the straddling pairs, independently of the numerical tie. A [smoother alternative](PatchTaper.md) changes both the sensitivity and the target. An arbitrary precision increase alone cannot provide a uniform continuity guarantee across this switch. Testing a particular codec requires showing that it merges such a pair. A [threshold study](PatchThreshold.md) tests two quantizers and compares when the weather becomes known.

[Plan](PatchResetPlan.md) · [Simulation](patch_reset.py) · [Results](patch-reset.txt)

Switch headers give heating rate, calls per hour, warm and cold air temperatures in °C and the tie case's switch heat, frozen flag, switch rime and two final bytes. Rows give the negative base-ten exponent of the offset, coverage and frost gaps at start, switch and end, two switch flags then two rime values in shallow/deep order, followed by peak roughness, component and angular differences for neural then analytic shading.
