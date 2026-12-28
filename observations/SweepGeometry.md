# Why lamp order can move drift without moving average error

A paired measurement can be sensitive to **which readings go together**. Compare two equal mixtures. One uses FF and RR, the other FR and RF. Each visit sees forward and reverse equally often for each storm pair. Scoring the schedules separately and then mixing gives exactly the same mean absolute response error. The terms are merely rearranged. Squared drift still depends on the pairing.

## Where did the error ranking go?

For packed frost under FF, main improved by 30.917 millionths of linear light relative to simultaneous measurement. The higher weight correction (both) worsened by 12.960. Their gap moved by 43.877, enough to erase the original 36.837 advantage for both.

Averaging signed readings **before** scoring tells a different story. Both improved by 7.582 but main improved by 46.899. The rank reversed even though each error fell. The averaged measurement uses twice as many readings. The [full changes](sweep-geometry.txt) include every comparison from the [original table](CrossFittedClock.md) and retain its simultaneous target.

## Recovering the missing late sensitivity

For each visit, take the signed wet-first minus dry-first light response under each direction. Let E be forward minus reverse at the early visit, L the same difference at the late visit and M the change from early to late after averaging directions. Inner products are means over the same pairs, registered sites and lamps. Their induced lengths are RMS values.

The matched drift vectors are M ± (L − E)/2. The crossed vectors are M ± (L + E)/2. Consequently the average **squared** drift of the two crossed schedules minus that of the two matched schedules equals the inner product of E and L. A positive difference requires alignment. Opposing vectors can reverse the result.

Write a, b, c, d for squared FF, RR, FR and RF drift. The squared length of M comes from the averaged score. The copied early endpoint under FR supplies the length of E. The other entries follow by expanding the squares.

- Squared length of L = a + b + c + d − 4‖M‖² − ‖E‖².
- E · L = (c + d − a − b)/2.
- M · E = (d − c − a + b)/4 and M · L = (d − c + a − b)/4.

| Frost | Arm | Early RMS × 10⁶ | Late RMS × 10⁶ | Cosine |
|---|---|---:|---:|---:|
| Packed | main | 617.322 | 656.382 | 0.304969 |
| Packed | both | 653.355 | 745.338 | 0.397838 |
| Packed | scaled | 609.188 | 650.878 | 0.322400 |
| Packed | coarse | 721.261 | 721.261 | 1.000000 |
| Raw | main | 354.737 | 352.713 | 0.999782 |
| Raw | both | 354.632 | 352.829 | 0.999738 |
| Raw | scaled | 354.724 | 352.702 | 0.999775 |
| Raw | coarse | 350.605 | 350.605 | 1.000000 |

The raw fitted responses were nearly parallel across visits. Packing changed their alignment as well as their size. For instance, main had a much larger packed direction difference but a similar crossed penalty in squared light units, 1.236 × 10⁻⁷ packed versus 1.251 × 10⁻⁷ raw. The coarse control retained alignment in both modes.

We checked the recovered Gram matrices against direct lamp products on the same 164 inspected synthetic pairs. The largest absolute entry discrepancy was below 3 × 10⁻²². The [diagnostic plan](SweepGeometryPlan.md) and [script](sweep_geometry.py) use the same fitted states and shading. The matrix cannot identify which storms generated the alignment. Equal mixtures here give each storm the same weights. Merely balancing counts across distinct storms makes a weaker guarantee.
