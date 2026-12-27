# A zero gap fell below a positive lower bound

In the [original transfer check](FrostTransfer.md), one thirteen-bit normal gap fell below its interval by 6.791049097820835 × 10⁻¹⁷. The measured gap was zero, a distance of 10⁻⁹ from either tie boundary. Its classification stayed correct.

The interval before applying the equality rules contained zero. One arm was then identified as exactly zero by repeated input counts. The other arm retained a numerical lower bound above zero. No between-arm identity was applied. We preserved the original missed enclosure.

## Where did the difference arise?

The [diagnostic](frost_gap_audit.py) formed each weather and schedule difference from exact ratios of the stored binary outputs and took square roots at high precision. It also recomputed the shader using the same binary feature coordinates, weights, gates and decoded frost inputs with decimal arithmetic. At both 60 and 100 digits the two calculations reproduced the original zero gap. Neither recomputing the output differences nor reevaluating the material brought the gap inside the interval. The checks locate a problem in the numerical enclosure. They do not isolate a single floating-point operation as its cause.

## A separate identity explains the zero

For this material, a zero frost fraction or zero coverage always returns the base normal and roughness. All such inputs can therefore share one key at a fixed site. Merging these keys forced zero drift in **both arms** of the missed case. Exact ratios of their individual outputs verified both identities. Replacing only the coverage byte by its actual gate still identified just one zero arm.

The [retrospective comparison](frost_zero.py) used four key rules. Raw keeps both source codes. Gate substitutes the actual coverage gate. Zero merges all base outputs. Both applies the two simplifications. Gate alone gave the same counts as Raw, and Both gave the same counts as Zero. Equal counts alone do not prove equal membership.

| Bits | Extra zero arms | Equal nonempty raw | Equal nonempty zero | Gained magnitude matches | Changed intervals | Raw misses | Zero misses | Unresolved |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 0 | 24 | 24 | 0 | 0 | 0 | 0 | 0 |
| 9 | 2 | 19 | 18 | 0 | 0 | 0 | 0 | 3 |
| 10 | 0 | 19 | 19 | 0 | 0 | 0 | 0 | 4 |
| 11 | 5 | 13 | 11 | 1 | 0 | 0 | 0 | 8 |
| 12 | 6 | 15 | 12 | 0 | 0 | 0 | 0 | 6 |
| 13 | 9 | 16 | 12 | 1 | 1 | 1 | 0 | 3 |
| 14 | 13 | 10 | 5 | 2 | 0 | 0 | 0 | 0 |
| 15 | 12 | 5 | 1 | 2 | 0 | 0 | 0 | 0 |
| 16 | 15 | 5 | 2 | 5 | 0 | 0 | 0 | 0 |

Extra zero arms count individual fitted arms. The remaining counts refer to storm pairs. An equal nonempty count can decrease when two nonempty maps both collapse to empty. Gained magnitude matches include these identities only if the original maps did not already imply equal magnitudes. No opposite nonempty maps, lost magnitude matches, excluded labels or incorrect definite decisions occurred under any rule. The extra identity changed only one pair’s numerical interval and left the unresolved counts unchanged.

The [gap diagnosis](FrostGapAuditPlan.md) followed the original violation. The [key comparison](FrostZeroPlan.md) followed the diagnosis. The second comparison cannot erase the failure in the first. Run `python -B penalties/test_frost_transfer.py` for both. The precise floating-point excess can depend on the numerical environment.
