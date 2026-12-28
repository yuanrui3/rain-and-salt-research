# Refining the reference before the skip reverses a small error difference

The original penalty comparison used ten-second reference steps before the common interval. Its two-second check refined only the final interval. **When the entire reference used two-second steps, the higher penalty gave slightly lower thickness contrast error.** The uncorrected solver retained the smallest error of the three methods throughout.

We changed only the target used for scoring. All forecasts kept their original starting states, fixed neural material and ten-second coverage. The target used its own reference coverage and analytic material in each replay. No forecast received a more accurate starting state.

| Prefix step (s) | Final step (s) | Thickness (µm) | Roughness (×10⁶) | Normal (×10⁶) |
|---:|---:|---:|---:|---:|
| 10 | 10 | +0.001284 | −15.373 | +0.499 |
| 10 | 2 | +0.001284 | −7.405 | +1.078 |
| 2 | 10 | −0.000649 | −15.373 | +0.499 |
| 2 | 2 | −0.000649 | −15.373 | +0.499 |

Each cell is the **higher minus lower** mean absolute error in the wet-first minus dry-first contrast. Positive means the higher penalty did worse. Normals use Euclidean distance between vector contrasts. We averaged 164 previously inspected pairs equally, including both schedules and all 16 sites for the material scores.

Changing only the final step changed one of 328 reference frost bytes and no coverage bytes. Changing the prefix instead changed one coverage byte and its effective gate, with no frost byte changes. Refining both intervals gave the latter counts again. The two refinements therefore cannot be treated as independent additive changes to the material scores.

With the full two-second reference, only one pair changed its thickness error ordering at the original 10⁻⁹ tolerance. The change in mean ordering does not establish a meaningful gain. Both differences are tiny relative to the original comparison’s roughly 1.63 µm errors. Schedule drift stayed fixed because it uses predictions alone.

The scalar replay checked every event boundary in all 328 histories for all four paths. A second scoring path reconstructed coverage and frost codes and evaluated the same material functions directly. These checks address numerical consistency, without establishing physical accuracy or convergence.

[Design](ReferenceCrossPlan.md) · [Scores and interactions](reader-reference-cross.txt) · [Calculation](reader_reference_cross.py) · [Independent checks](test_reader_reference_cross.py)

[Attributing the reversal](ReferenceProjection.md) · [Continuous target](ReferenceLimit.md)
