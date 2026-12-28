# Can a save be decoded on a different clock?

With 88 equal-width save cells, **1,497 bins** are needed before every finer equal-bin action clock meets the mean target of one wrong timestamp. The [earlier result of 765](PulsePeriod.md) allowed the encoder to change with each clock. In 307 cases an optimized save passed and the existing equal-cell save failed. This comparison concerns a specific encoder. Other fixed encoders might do better.

| Clock bins | Existing save, mean errors | Reoptimized save, mean errors |
|---:|---:|---:|
| 175 | 5827653/5390000 | 122499/122500 |
| 176 | 351/352 | 351/352 |
| 256 | 46683/45056 | 16497/16384 |
| 765 | 3820739/3814800 | 28899/28900 |
| 1,496 | 50895/50864 | 8926983/8952064 |
| 1,497 | 43750005/43824176 | 993213/996004 |

The [exact counts](pulse-fixed.txt) determine all decisions. The first pass is at 176, followed by 773 failures. The save records which of K equal cells contains the threshold q. The pulse acts at an independent uniform time t. The decoder sees only its bin out of B. Both times are normalized to the same unit interval. Exactly 351 timestamps differ between the two possible outcomes.

## Why the midpoint matters

As in the [clock derivation](PulseClock.md), each message calls for a switch at a bin boundary. Its error probability integrated over the cell is the area under the absolute distance from q to that boundary. This area grows with distance from the cell midpoint. Choose the nearest boundary, settling ties either way.

Measure length in units of 1/(2BK). Each cell has half-width B. If the chosen boundary lies d units from its midpoint, the area in squared units is B² + d² for d ≤ B, from two triangles. For d > B a trapezoid gives 2Bd. The second formula matters on coarse clocks.

The displacement d never exceeds K. For B ≥ K the expected count is at most 351/(4K) times (1 + K²/B²). For K = 88 this guarantees a pass from B = 1,649 onward. Checking every count through that bound suffices.

The [check](pulse_fixed.py) also computes the smaller area on either side of the diagonal in each message and clock rectangle without assuming a switch. The [plan](PulseFixedPlan.md) specifies the small grid and large examples for that test. This average under independent uniform timing gives no worst-case guarantee.

[Clock offsets](PulseOffset.md) test the same save when the grid boundaries shift.
