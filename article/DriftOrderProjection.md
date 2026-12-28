# Why repacking restored the raw values

[Plan](DriftOrderProjectionPlan.md) · [Decomposition](drift-order-projection.txt) · [Calculation](drift_order_projection.py) · [Decimal check](test_drift_order_projection.py)

Across the original split and all 32 reassignments, every half normal returned to the same component values after normalization and repacking. This holds for both ideal normalization and the specified binary32 sequence. There were no changed values to cancel in the four-cell contrasts. We checked the rounding cells by squared integer inequalities and separately with 60-digit arithmetic.

This is a property of the inspected inputs. For example, a constructed unit vector with x = 0.1341, y = 0 and positive z rounds to (0.1341552734375, 0, 0.9912109375). Normalization and repacking change z to 0.99072265625. This example was found by scanning x in increments of 0.0001 outside the experiment.

## What flipped on assignment 29?

Here the numbers are differences of **mean squared** drift, scaled by 10¹⁰. Their signs order the RMS scores. The [original tie rule](DriftOrderFolds.md) applies to the RMS difference itself.

| Normal output | x | y | z |
| --- | ---: | ---: | ---: |
| Binary64 | −0.992 | −0.710 | −0.012 |
| Widen and normalize | −0.732 | −0.767 | −0.011 |
| Raw half | −0.669 | −0.761 | +3.634 |

The positive z term outweighs both negative terms for the raw vector. To separate length from direction, write each stored vector as its unit direction u plus radial remainder e. The signed four-cell difference Δ is linear, so its squared length splits into ‖Δu‖², twice the dot product of Δu and Δe, and ‖Δe‖². Taking the same average and arm difference gives −1.511, −0.005 and +3.720 in these units. The radial term alone exceeds the other two combined in magnitude. This explains the raw sign change without establishing a visible lighting change.

[Can we store just two components?](DriftOrderXY.md)
