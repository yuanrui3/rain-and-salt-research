# Store two components and reconstruct the third

[Plan](DriftOrderXYPlan.md) · [All rows](drift-order-xy.txt) · [Reconstruction](drift_order_xy.py) · [Independent check](test_drift_order_xy.py)

All inspected normals had positive z. We stored x and y as nearest-even half values and computed the positive square root of 1 − (x² + y²) in binary32. The smallest radicand exceeded 0.9937. The nominal payload drops from 48 to 32 bits per normal, a third less before packing and alignment. This does not predict the size of a cooked game or the cost of a shader.

| Reconstructed z | Maximum vector error | Maximum length error | Changed directions among 32 reassignments |
| --- | ---: | ---: | ---: |
| Keep binary32 | 3.177243e-05 | 4.468960e-08 | 0 |
| Round back to half | 2.439305e-04 | 2.438655e-04 | 1 |

Errors are maxima across all 33 assignments, including assignment 0, against the binary64 vector and length one respectively. Direction counts use the signed RMS drift difference relative to the binary64 baseline. The same counts hold relative to the widened three-component path. Both variants preserved assignment 0 and every joint decision.

On assignment 29, retaining binary32 z gave a normal RMS difference of −6.987 × 10⁻⁷. Rounding z to half returned the raw positive difference. In fact the latter reproduced every raw z on the inspected inputs. The outcome suggests a specific test for a renderer that keeps the reconstructed component in registers. A normal with negative z would require an additional sign or a different representation. No timing, device fidelity or visibility result follows from these CPU tests.

[How many bits?](DriftOrderFixed.md)
