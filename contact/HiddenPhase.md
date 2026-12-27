# Losing the surface label ruled out 100 of 111 minimum panels

The minimum stayed at **nine sites**. But only 11 of the 111 smallest designs in the [earlier comparison](ChangingLoss.md) could still identify the past shift without knowing which synthetic surface produced the readings. All 11 also identified the surface. Even among larger panels every design recovering the shift alone could recover both labels here.

## What changed?

One of four phase seeds determines the spatial pattern of the neural roughness field. A single seed applies to the entire walk. The observer knows the four candidate tables, the locations, the applied motion and the missing index at each visit. In the first task the observer also knows the seed. In the second and third tasks it remains hidden.

At each of 16 registered sites we take the signed difference of rounded eight-bit roughness values for depths 128 and 127 after applying the same unknown past shift and known motion to both. The shift ranges from −16 to 16. One selected site may disappear per visit. Its identity may change. We require recovery on every allowed walk reaching a span of two within 16 ticks.

| Task | Valid panels | Minimum sites | Sets at minimum | Original 111 retained |
|---|---:|---:|---:|---:|
| known | 4944 | 9 | 111 | 111 |
| shift | 3774 | 9 | 11 | 11 |
| joint | 3774 | 9 | 11 | 11 |

The first minimum panel in index order was 0, 1, 2, 3, 4, 5, 9, 13, 15 in all three tasks. It had zero confusable pairs in each task, as did the full set of 16 sites. Testing just that first panel would have missed the loss of design choices.

## A panel that needed the label

The [follow-up selection rule](HiddenWitnessPlan.md) takes the first lost panel in index order, sites 0, 1, 2, 3, 4, 6, 7, 8, 9. It has three confusable pairs with different shifts. For example, phase 100 with shift +6 and phase 101 with shift +13 produce these identical sequences when site 0 disappears. Read left to right in increasing order of retained index.

| Offset | Missing | Readings in both cases |
|---:|---:|---|
| 0 | 0 | 0 0 0 1 1 0 1 0 |
| -1 | 0 | 1 1 1 0 0 1 0 1 |
| -2 | 0 | 0 0 0 1 1 0 1 0 |

Even a fixed omission suffices for this example.

## Verification

There are 132 candidates, one per phase and shift. With phase supplied we compare pairs within each phase. For shift recovery we compare every pair with different shifts, including across phases. Joint recovery adds pairs that differ only in phase. A pair survives as an ambiguity when every visit has at most one distinguishing site. As [before](ChangingLoss.md), it suffices to check the three minimal intervals. Repeating an offset can repeat the same loss.

Run `python -B contact/test_hidden_phase.py`. The [search](hidden_phase.py) filters all 65,536 panels using site masks. The [second calculation](test_hidden_phase.py) reconstructs the tables, represents each site by the set of panels containing it, and checks the membership of every panel. It separately projects the witness readings after each possible omission.

The [plan](HiddenPhasePlan.md) uses the same four inspected surfaces. Equality of the two hidden tasks is an observed property of this finite collection. Other phases, noisy observations and tracking errors could change it. [Adding normal channels](PhaseChannels.md) produced ten designs that recovered the shift without recovering the phase.
