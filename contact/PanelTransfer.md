# A panel that worked on one surface failed on all three others

Six sites identified every past displacement on the [original synthetic surface](Passive.md) once the observed path spanned two units, even if one site was missing. **The same six sites failed this test on each of three other surfaces.** Changing the phase of the material changed which locations carried useful information.

We fixed sites 0, 1, 4, 7, 11 and 13 before computing these results. The [plan](PanelTransferPlan.md) uses four surface seeds from the [published material study](../materials/Design.md). These surfaces were previously examined. This is a new question about existing examples. It provides no fresh holdout.

## What changes across surfaces?

We reuse the same network, UV locations, eight-bit rounding rule, ordered starting depths and 33 candidate displacements. The reader knows which surface is present, all applied moves and which site is absent. Each remaining site returns its exact contrast at every visit.

A path spanning two units visits at least one of three intervals containing zero. For each surface we checked all three intervals and all six possible losses. The worst count is the smallest number of distinguishable displacement classes after deletion. A pass needs 33. The required span is the smallest span that always suffices on paths of up to 16 ticks. The final column counts all six-site panels that pass at span two on that surface.

| Surface seed | Worst count with fixed sites | Required span | Successful six-site panels |
|---|---:|---:|---:|
| 100 | 33 | 2 | 9 |
| 101 | 23 | 8 | 39 |
| 102 | 27 | 5 | 48 |
| 103 | 25 | 7 | 0 |

Seed 102 supports more six-site choices than seed 100, yet the original choice fails there. On seed 103 even choosing a different six-site panel cannot guarantee separation at span two.

## Examples of lost distinctions

Each row gives two different past displacements that produce identical contrast time series on the five remaining sites. The offsets are listed in visit order.

| Surface seed | Missing site | Visited offsets | Indistinguishable displacements |
|---|---:|---|---|
| 101 | 13 | 0, −1, 0, 1 | −16 and −10 |
| 102 | 7 | 0, −1, 0, 1 | −16 and −2 |
| 103 | 4 | 0, 1, 2 | −15 and −9 |

## Choosing sites after inspecting all four surfaces

A joint search found 34 panels of eight sites that pass on all four surfaces. No smaller panel suffices. The first in index order uses sites 0, 1, 2, 3, 4, 8, 11 and 13. These sites were selected using the same surfaces on which success was measured. A transfer claim would require another evaluation.

When [the missing site can change](ChangingLoss.md) between visits, the minimum rises from eight sites to nine across the same four surfaces.

Run `python -B contact/test_transfer_panel.py`. The [search](transfer_panel.py) counts sites separating each pair. The [independent check](test_transfer_panel.py) reconstructs the network outputs from the saved weights and checks the rounded codes. It marks any subset of sites where a pair agrees as insufficient, then tests every possible site deletion. It also checks all reachable path intervals by propagating the current position and both extrema. On these four surfaces every roughness value was more than 10⁻¹² from an eight-bit rounding boundary.

This calculation assumes a common displacement across sites and a known material table for each surface. It does not measure visibility, tracking error or performance on real surfaces.
