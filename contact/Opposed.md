# Opposite lights must agree on the same scale

Suppose two lights from opposite sides each give intensity 1. A second pair on the perpendicular axis each gives 2. Both pairs separately suggest a flat surface. But their sums disagree. No single normal and diffuse gain explains the four observations under the [declared lighting model](Paired.md).

[Projection](paired.py) · [Vertex check](test_paired.py) · [Results](paired.txt) · [Geometric context](Relief.md)

## A one-dimensional test

Use the first two readings A and B, a slope p in [s,t] and an unknown positive scale k. The readings must contain 4k−3kp and 4k+3kp. Therefore kp must belong to three intervals at once.

    [ks, kt]
    [(4k−A.high)/3, (4k−A.low)/3]
    [(B.low−4k)/3, (B.high−4k)/3]

Closed intervals on a line have a common point if every pair overlaps. Comparing each lower endpoint to each upper endpoint gives

    k ≥ max((A.low+B.low)/8, A.low/(4−3s), B.low/(4+3t))
    k ≤ min((A.high+B.high)/8, A.high/(4−3t), B.high/(4+3s)).

All denominators are positive on the allowed slope domain. Repeat on the other axis and intersect the two scale ranges. This is sufficient because at a fixed k each axis can choose its own slope independently. The solver returns a witness at the lowest compatible k. Its implied gain is 5k√(1+p²+q²). The gain is unrestricted apart from positivity.

## Exact verification

We also solved the three-variable inequality system for (k,kp,kq) by enumerating triples of boundary planes. Strictly positive, bounded readings bound k away from zero and infinity. The slope limits then bound the remaining coordinates. A nonempty feasible polytope attains each linear extremum at a vertex, including when it lies in a lower-dimensional plane. Exact integer determinants gave the same endpoints or rejection in all 1,875 cases.

| Slope domain | Fails at least one pair | Passes both pairs but fails together | Jointly feasible | Of those, unique k |
|---|---:|---:|---:|---:|
| Full square | 0 | 274 | 351 | 229 |
| Flat | 400 | 114 | 111 | 109 |
| Restricted signs | 225 | 216 | 184 | 143 |

Run `python contact/test_paired.py`. These counts depend on the invented grid. A unique scale need not imply a unique normal. A failed check could reflect gain drift, lamp calibration, non-diffuse reflectance, registration error or a changing surface. Use this test on separate calibration observations only. It neither identifies the cause nor measures neural shading performance.
