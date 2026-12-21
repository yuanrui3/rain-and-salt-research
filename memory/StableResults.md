# Two nights lost their weather order when the frost code had to stay fixed

**A shared five-bit code separated 510 of 512 nights without changing a single history’s code between solver steps.** The remaining two collisions were unavoidable at any bit depth for a shared nondecreasing code of arrival frost. On one of those nights, the two orders had disjoint ranges. Other histories linked them.

We replayed each of 512 synthetic windshield nights twice, changing the integration step from two seconds to ten. Each night has a rain-first and a cold-first history. **Changing code** means one history gets different codes at the two steps. **Collision** means opposite orders on a night get the same code at the indicated step. A code that never changes can still lose information about weather order.

## How much information can a stable code keep?

Every history defines a closed interval between its two arrival frost readings. A nondecreasing code with the same value at both endpoints must give the whole interval that value. If another interval touches it, both intervals must get the same code. See the [two-night example](StableExample.md).

The 1,024 replay intervals formed 563 connected components. The largest contained 53 histories. One night had a direct overlap between its two intervals. One additional night had both intervals in a single component only through a chain. In the remaining 510 nights the two intervals belonged to different components.

| Code | Histories changing | Nights with a change | Collisions at 2 s | Collisions at 10 s |
|---|---:|---:|---:|---:|
| Constant | 0 | 0 | 512 | 512 |
| Uniform five bits | 17 | 17 | 252 | 251 |
| Uniform eight bits | 108 | 108 | 121 | 121 |
| Earlier 28 cuts | 26 | 26 | 0 | 0 |
| Minimum stable cuts for separable nights | 0 | 0 | 2 | 2 |

Counts in the first numeric column use 1,024 histories. The remaining columns count nights out of 512. The earlier cuts are one [particular solution](Separation.md) chosen without the stability requirement. The original construction still separates both orders within each replay. The number of changed histories for these cuts need not be the smallest possible.

The earlier 28 cuts separated all nights but changed the code for 26 histories. With stability required, 27 cuts were necessary and sufficient for the 510 separable nights. That gives 28 levels, which fit in five bits. **The primary test failed** because the other two nights still collided. More levels cannot break a chain while preserving monotonicity and stability.

## Lower bounds on action response error

The action response is the value after 180 seconds of idling with automatic defrost minus the value after staying parked for the same time. A predictor starting from the stable code can know the step and all forcing shared by the two orders. On a forced collision it receives identical inputs for the two histories. It therefore has to give the same response for both. By the triangle inequality its mean absolute error across the two histories is at least half the distance between their responses.

| Step | Collision source | Nights | Frost | Roughness | Normal |
|---:|---|---:|---:|---:|---:|
| 2 s | Direct overlap | 1 | 0.000099047213 | 0.0000539961 | 0.0000052417 |
| 2 s | Chain only | 1 | 0.000840453622 | 0.0003722373 | 0.0000460984 |
| 2 s | All forced | 2 | 0.000939500835 | 0.0004262334 | 0.0000513401 |
| 10 s | Direct overlap | 1 | 0.000128491275 | 0.0000697072 | 0.0000068746 |
| 10 s | Chain only | 1 | 0.000800550255 | 0.0003512989 | 0.0000438354 |
| 10 s | All forced | 2 | 0.000929041529 | 0.0004210061 | 0.0000507100 |

Each row sums the indicated contributions and divides by **all 512 nights**. The first two rows of each replay add to its third before rounding. We count zero for nights whose orders could be distinguished. That convention gives a lower bound, with no assumption that predictions on those nights would be correct.

Frost is a unitless scalar. The [analytic material](../interaction/Plan.md) converts each frost endpoint into roughness and shading normals at the same 64 sites on the glass. For each site we take the absolute difference of the two roughness responses or the Euclidean length of the difference between two vector responses. We average over sites within each night. The normal values are distances in vector space, not angles.

In both replays the chain contributed more than the direct overlap to all three bounds. Checking each night alone would therefore miss the larger contribution on these examples. The bounds remain small on average and do not estimate how often such a chain would occur elsewhere.

## Checks and limits

The [protocol](StablePlan.md) fixed the decision before scoring. We reused inspected training nights. The threshold table can depend on all their arrival readings and its storage is excluded. An explicit weather-order bit would meet both requirements by construction. It would require information outside the scalar reading. An encoder with a separate table per step or occasional changes in code solves a different problem.

We checked the [threshold search](stable.py) by [enumerating legal cuts](stable_audit.py) and finding the longest chain of disjoint requirements. A [graph replay](stable_verify.py) reconstructs connected components and verifies the controls and scalar bounds. The material check independently evaluates each site with scalar trigonometry and recovers the earlier constant and uniform eight-bit bounds. Original [counts and frost results](stable.txt) and [material results](stable_material.txt) are included. No new weather, trained network, camera or perceptual comparison enters this study.

```sh
python -B memory/stable_score.py | cmp - memory/stable.txt
python -B memory/stable_material.py | cmp - memory/stable_material.txt
python -B memory/stable_verify.py
python -B memory/test_stable_report.py
```
