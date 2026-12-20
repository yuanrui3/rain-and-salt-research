# A tie at both ends of a time skip can hide a difference in between

Suppose a player leaves and returns twice. At departure the average trail damage is the same under both visit histories. At the second return it is also the same. Can the simulation forget which history occurred?

Use the [two-site example](Patch.md) with **raw** loss, before dividing by 31/32. Site A has weight 8/9, site B has weight 1/9. Both histories experience the same future. First halve the loss at A alone, then halve it at B alone. These are local recovery events on the same calendar in both histories.

| When observed | Five passes together | Five spaced visits | Spaced minus together |
|---|---:|---:|---:|
| Departure | 527/576 | 527/576 | 0 |
| After A recovers | 31/64 | 97/192 | 1/48 |
| After B also recovers | 527/1152 | 527/1152 | 0 |

Reversing which site recovers first reverses the intermediate contrast. Both orders have the same endpoints. An uninterrupted step that returns only the final average can be exactly right even though a player returning midway would see the wrong state.

## How much memory is enough?

At departure the spaced-minus-batch differences in raw loss are −3/64 at A and +3/8 at B. Their weighted contributions are −1/24 and +1/24. For any subsequent local affine updates shared between histories, multiply the slopes at each site to get cumulative slopes s_A and s_B. Additive terms cancel between histories. The difference in patch averages is exactly

    (s_B − s_A) / 24.

A shared new pass halves the difference. It does not erase it. Equal cumulative slopes conceal the difference at that reading. Only when both slopes are zero is all local contrast gone in this pair. These statements assume separate site updates with no transport.

Any deterministic predictor given only the tied initial patch means and the same future events must issue the same answer for both histories. After A recovers it must miss at least one by **1/96** in raw loss. The midpoint attains this worst-case bound for these two possibilities. The [earlier cancellation](Patch.md) holds for every added rate in that family, so retaining more such patch means cannot help here.

For arbitrary two-site losses, retaining the mean M and the signed difference C = A − B suffices. Recover A = M + C/9 and B = M − 8C/9 before updating. For unrestricted pairs on an open set, a linear summary must have rank two to predict both the departure mean and the mean after A recovers. Their coefficient rows (8,1)/9 and (4,1)/9 are independent. For just the two fixed histories one bit can label the alternative. The rank argument gives no general bit bound.

## What the test checks

Run `python -B trampling/test_return.py`. The [exact replay](test_return.py) includes both recovery orders, identical recovery on both sites, a new shared pass and complete clearing. It compares separate sites with a direct update of the mean and difference. One-step and split updates must agree at every common observation time. Inserting an observation alone never changes either site. The example concerns what the simulator retains during a skip. It provides no visibility threshold for a rendered trail.
