# A surface can look stable in every adjacent comparison and change when it returns

**All 2,016 adjacent comparisons missed the reversal of surface detail. All 278 comparisons across a gap detected it.** The opposite problem appeared with a sliding pattern. Its normals changed by 7.34° on average between adjacent views but returned exactly to their original directions within numerical tolerance after one turn.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/f60c56fc1a0d560a193f26a28b5225f19bebb47d/motion/ReturnPlan.md) · [Every summary in both directions](returns.txt) · [Original turn](README.md)

## Which checks caught which faults?

We followed 216 fixed points on one simulated sphere for two turns in 18° steps. We transformed shading normals back into object coordinates. A point qualified when the geometric normal had a camera-facing component of at least 0.6. Leaving that viewing range could happen before the point passed behind the sphere.

Attached retains the reference detail. Smooth removes it. Sliding moves the pattern with the viewing angle. Flip reverses the two tangent components of the attached normal each time the point re-enters the accepted range, starting from the correct detail at its first sighting.

| Forward turn | Adjacent | Across gap | Same pose one turn later | Error against reference |
|---|---:|---:|---:|---:|
| Attached | 0 | 0 | 0 | 0 |
| Smooth | 0 | 0 | 0 | 5.54 |
| Sliding | 7.34 | 7.94 | 0 | 6.99 |
| Flip | 0 | 11.09 | 11.09 | 5.42 |

Entries are mean angles in degrees. We averaged within each ID first, then gave each ID equal weight. The reference column uses all 2,510 accepted observations. Smooth passed all three stability checks despite missing detail at every observed point. Flip reached 16.31° of error across a gap. Sliding changed in every adjacent comparison and passed all 216 same-pose checks.

There were 432 arrivals and 432 departures. Of the arrivals, 278 had an earlier sighting. In 188 cases the gap contained 14 missing views and in 90 it contained 15. We used only the first sighting in the initial turn for each same-pose comparison. All 216 IDs contributed to every column. The independently initialized reverse turn gave the same counts, means and maxima at the reported precision. We kept both directions separate. These are repeated observations of one constructed surface.

## Why both kinds of comparison matter

Consider one point whose physical material stays fixed. Suppose it appears in r separate runs of consecutive frames. Even perfect agreement on every adjacent frame allows r independent choices of the shading normal. Each run could use a different constant vector.

Connect the last sighting of each run to the first sighting of the next. These r−1 additional comparisons suffice for equality across all observed frames if all tested angles are zero. They are also minimal among pairwise equality checks with the adjacent comparisons already supplied. Each added comparison can join at most two connected components. If any remain disconnected, choose two different unit normals on different components. All tested differences still vanish.

With nonzero tolerances the angular distance between two observed normals is at most the sum of the tested angles along any connecting path, by the triangle inequality. A small average does not guarantee a small maximum. None of these checks determines the unseen trajectory or whether the common normal is correct. A changing material requires a reference for the expected change.

## Reproduction and limitations

Run `python -B motion/test_returns.py`, then `python -B motion/returns.py` and compare stdout with [returns.txt](returns.txt). The [track tests](test_returns.py) cover all 510 binary visibility patterns of lengths one through eight repeated twice with a final pose, uneven track lengths, missing links and invalid inputs. The [matrix calculation](returns.py) uses the original geometry. The [scalar replay](check_return.py) independently enumerates sightings, computes sliding angles in polar coordinates and checks a reversal against twice the arctangent of the tangent length divided by the radial component. Membership and counts must agree exactly. Individual angles and summaries must agree within 10⁻⁹ degrees.

The object, visibility rule and normal patterns are synthetic. Changes below the angular tolerance count as ties. This is a numerical tolerance. It cannot establish what a player would see. No camera footage, engine captures, training or new weather histories enter this comparison.
