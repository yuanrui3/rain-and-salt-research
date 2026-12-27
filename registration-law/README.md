# Two calibration histograms can miss the dependence that matters

Suppose a reference image shifts horizontally and vertically. Each offset is uniform between −1 and 1, and the two offsets have zero correlation. How often are **both** offsets smaller than half a unit in magnitude?

The answer can range from zero to one half. Draw a uniform magnitude U between 0 and 1, and give each axis an independent fair sign.

| Horizontal magnitude | Vertical magnitude | Probability both are below 1/2 |
|---|---|---:|
| U | 1 − U | 0 |
| U | An independent draw | 1/4 |
| U | U | 1/2 |

Each marginal gives probability one half to the central interval, so the joint event cannot exceed that. All three cases have the same marginal distributions and covariance. This example asks whether the two errors are small together.

The [experiment](Plan.md) asks how much this distinction matters for [the contact maps](../shared-shift/Results.md). Those maps measure changes in shading normals and roughness after a stamp. The earlier area bounds describe independent uniform offsets. Here we allow the same uniform marginals to occur together in other ways. [Results and figure](Results.md) show two explicit distributions with the same marginals. A [follow-up construction](ZeroCov.md) retains both win rates while forcing the correlation to zero.

The [expected error design](Risk.md) asks whether the pairing can also reverse the sign of the mean loss difference. [All four expected errors](Means.md) favour the network even under a pairing with zero simultaneous wins. The report includes exact checks and reproduction commands.

## Why the boundary matters

If X equals Y, both can be uniform while all their probability lies on a diagonal. For the event X > Y a grid with m bins per axis encloses the lowest probability between 0 and 1/m. It encloses the supremum between 1 − 1/m and 1. To see the upper extreme, pair each horizontal bin after the first with the preceding vertical bin and wrap the first bin to the end. The supremum is one, but X > Y almost surely would give unequal means.

Cell bounds can also remain wide indefinitely. Asking simultaneously for X > Y and Y > X is impossible, yet every diagonal cell straddles both boundaries. Even a very fine grid allows an upper envelope with probability one when all mass lies in those cells. We preserve such uncertainty.

## Reproduce the invented checks

From the repository root, run

```sh
python -B registration-law/test_law.py
python -B registration-law/test_fields.py
```

The [assignment tests](test_law.py) cover 1,187 small matrices by exhaustive permutations, including integer costs from zero through four. They also check the examples above and reject invalid certificates. The [field tests](test_fields.py) independently reconstruct 288 invented sign grids using tent functions, verify reflections preserve mass and check refinement with both signs. The tests use no camera or material data.
