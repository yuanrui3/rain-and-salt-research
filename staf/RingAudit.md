# Independent check of the two-site calculation

An independent floating-point traversal reproduced all 12 rows of the [box counts](ring-box.txt). It reconstructed the lamp responses in Cartesian coordinates, tested geometry with integer arithmetic and evaluated children in a different order. The nearest computed ratio to the pruning cutoff was about 6.64 × 10⁻⁹ away. Every ratio cap agreed within 10⁻¹¹ and every error floor within 2 × 10⁻¹⁰. These numerical checks do not replace the rational bounds.

In 100 synthetic pair settings we also tried all 24 permutations of the four lamps. Pairing by sorted order attained the largest minimum ratio in each case. These are 2,400 evaluations of a deterministic inequality. No new observations were collected.

The [test](test_ring_audit.py) checks the displayed limits and tabulated values in the [derivation](RingBox.md) against the computation, then requires rejection when any of the last row's four counts, ratio or threshold is replaced by zero.

[Plan](RingAuditPlan.md) · [Output](ring-audit.txt)
