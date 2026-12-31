# A check with point rates instead of hourly totals

A string of binary hourly depths is not necessarily the integral of a nonnegative, linearly interpolated sequence of hourly rates. For instance, a wet hour between two entirely dry hours would have zero rate at both ends. Here is a separate construction for **hourly point rates**. The [four-bit result](Window.md) about dimensions concerns binary totals and does not automatically apply to point rates.

Use the same two columns of four-bit strings and the same weights. The bits now give rates of 0 or 8 mm/h at hours 1 through 4, with fixed zero rates at hours 0 and 5. Integrate linearly between the six knots. A single wet bit delivers 4 mm in each of two successive hourly bins. With multiple bits the depths add, with at most 8 mm in any bin. Consider only the same warm constant-area update and no other inputs. Use a five-hour stop and a return at minute 330 before sunset at minute 360.

**Every whole-hour window still agrees.** A depth over a block of whole hours is a linear combination of the bits. If either outside bit has zero weight, summing the signed probability difference over it cancels the difference. If both have nonzero weight, the interval starts by hour 1 and ends no earlier than hour 4. Both middle bits are then fully included, with the same coefficient. Swapping them again cancels the difference. This covers all fifteen windows. The one-time rate distributions agree as well.

**The opportunity still differs.** With one wet bit i the fifth pre-recharge excess is

    Wᵢ = r⁴X + 4(r^(5−i) + r^(4−i)),

with the same X = C−8 and r = exp(−1/48). No capacity is exceeded. This quantity strictly increases in i. Use the midpoint between rW₂ and rW₃ as the new terminal cutoff and retain the 1 mm runoff ceiling. Two or more wet bits imply total runoff of at least 8−4(1−r)C > 3 mm. Again only 0010 and 0001 succeed. The two issues give trip payoffs −1/7 and +1/7. These constructed thresholds serve only to test the forecast representation.

**A fractional window can detect this difference.** For the interval from hour 1.5 to hour 4 the coefficients on the four bits are (1,7,8,4) mm. For example, the tail of the first triangle contributes one eighth of its area, and the second loses that same fraction. A assigns probability 1/7 to 7 mm and B assigns zero. The ambiguity concerns a fixed set of time boundaries. It need not persist under richer observations.

[Exact checks](check_knots.py) compare distributions and verify the scalar inequalities. This illustration is about rainfall support and a fixed analytic transition, without an evaluation of any learned planner.
