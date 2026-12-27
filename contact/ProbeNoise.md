# A one-cell location error can dominate a one-code reading error

At a known site, eight-bit neural roughness distinguished all 17 levels even if the reading moved by one code in either direction. If the site could instead be the center or one of its axial neighbors, **none of the 221 neighborhoods** guaranteed recovery at that precision. The analytic reference showed the same failure. The linear control ignores position and passed throughout.

| Neural roughness | Exact site | Center or axial neighbor | Any site |
|---|---:|---:|---:|
| 8 bits, exact reading | 221/221 | 4/221 | 0/1 |
| 8 bits, ±1 code | 221/221 | 0/221 | 0/1 |
| 12 bits, exact reading | 221/221 | 114/221 | 0/1 |
| 12 bits, ±1 code | 221/221 | 10/221 | 0/1 |

Each entry counts uncertainty sets in which every level can be identified. The global column tests a single set of all sites. A failed neighborhood needs only one ambiguous pair. It need not be ambiguous at every level.

## An explicit indistinguishable pair

At eight bits, level 1 at grid site 13 gives code 32 and level 2 at site 0 gives 34. The sites are neighbors. Either reading can become **33** under the allowed error. A history that clips all inputs to zero and adds one unit at the first site is therefore indistinguishable in the worst case from a history that adds two at the second site. Even adaptive queries can receive the same answer at every step.

For each level we formed the union of all possible readings. Two levels overlap exactly when some two unperturbed codes differ by at most twice the error radius. The [enumeration](probe_noise.py) checked this using sorted codes. A [second implementation](test_probe_noise.py) checked all 162 rows by comparing site pairs directly.

Across the tested 4–12 bits, known sites needed six bits for exact readings in all modes. With one-code error they needed eight for neural and analytic materials and seven for the linear control. Neither spatially varying material passed every neighborhood at any tested width, even without noise. These are finite worst-case tests of [registered synthetic roughness](ShadeProbe.md). They provide no estimate of typical sensor errors or what a player sees. See the [plan](ProbeNoisePlan.md) and [all counts and witnesses](probe-noise.txt).
