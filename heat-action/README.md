# Saving a state before an optional heat input

A player can resume a scene and then change it. A saved state should support both continuing as before and asking what the intervention changed. We test this distinction with a synthetic input applied immediately after loading. The [protocol](Plan.md) fixes the action and the domain.

## A difference can switch twice

Let initial heat be uniform on [0,1]. An indicator equals one at heat below 0.55 and zero otherwise. Add 0.10 with saturation at one. With or without the addition the indicator switches only once. Restoring 0.50 therefore predicts a majority value for both runs separately. But the change caused by the action is −1 on [0.45,0.55) and zero elsewhere. The restored heat predicts −1 and incurs expected squared contrast error 0.90. Predicting zero costs 0.10. This example does not involve the pond data.

## A sufficient condition for many outputs at once

At each forecast and time, take the ordered pair of symbols from the two runs. Require that the pair changes at most once over each saved interval. Every deterministic readout of that pair then also changes at most once. This includes each run on its own and the difference of two registered normal vectors or scalar roughness values, provided the site readouts are fixed functions of the symbols.

Under uniform initial heat, the exact interval midpoint now selects a majority value for each such readout. Among choices constrained to replay one initial heat this simultaneously minimizes every additive sum of symmetric nonnegative mismatch costs with zero cost at equality. For two values, selecting one incurs the other side’s probability times the mismatch cost. The conclusion covers squared distances between contrast vectors even though those vectors need not have unit length. Separate one-change conditions are insufficient, as the example shows. A decoder allowed to invent an intermediate contrast can have smaller squared loss.

This criterion can be conservative. Two symbol changes might leave a particular contrast unchanged. We count boundaries sufficient for the paired symbols, without claiming they are necessary for that contrast.

## Translating a cut

For integer grid denominator M, an original change strictly inside cell j has heat between j/M and (j+1)/M. Raising heat by s/M moves this change into cell j−s when j ≥ s and removes it otherwise. Saturating at one adds no change if the target is already constant near one and at one. The order inside a cell is immaterial to the one-change test. Two distinct changes of the same key inside one cell cannot be separated. Simultaneous changes of the same key must first be coalesced or excluded by a certificate of strict separation.

For repeated changes in cells i and j with i ≤ j, a cut between them must have integer numerator in [i+1,j]. Scanning by increasing j and placing a boundary at j whenever the latest boundary fails to cover the interval is optimal. Each such step has a witness interval disjoint from all previously selected witness intervals. The witnesses certify the lower bound and the selected points attain it. This is the [endpoint construction](../endpoint-replay/README.md) with a new definition of which changes must be separated.

## A failed table can still have the right size

Take four grid cells numbered 0 through 3. Place two changes of one coordinate in cells 1 and 3. Without a pulse, splitting at boundary 3 separates them. A one-cell pulse moves them into cells 0 and 2, both below that boundary. The old table fails. Yet moving its single boundary to 2 separates both histories individually. Only the paired condition requires all three internal boundaries, because the four cells now each contain one change of the ordered pair.

Thus a violation count on the old partition and the minimum number of records answer different questions. The [example test](test_order_score.py) checks the actual split locations.

## If the player can choose the pulse size

A [separate derivation](Range.md) gives exact boundary rules for a whole grid of possible amplitudes without listing every amplitude. It assumes unknown positions inside the switch cells. The only examples for this extension are constructed grids.

## If different symbol pairs produce the same contrast

An [incidence vector test](Incidence.md) checks a chosen replay against every common scalar or unit normal lookup on the symbol alphabet. It can certify cases that have several changes. This result is about squared error on action differences. The partition comparison still counts paired changes directly.

## If the pulse arrives after freezing begins

[Waiting 30 minutes before the pulse](Delayed.md) exposes a discontinuity in the rule for retaining rime.
