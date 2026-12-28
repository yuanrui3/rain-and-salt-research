# One grid step is enough

[Plan](RegistrationRadiusPlan.md) · [Scores and orders](registration-radius.txt) · [Calculation](registration_radius.py) · [Checks](test_registration_radius.py)

Moving rows to axial neighbours within one centimetre sufficed for each [possible reversal](RegistrationRank.md). No smaller positive displacement exists on the grid. The table minus neural normal error gaps below are in millionths. Positive gaps favour the neural predictor.

| Second | Registered gap | Maximum gap within 1 cm | Rows moved by this assignment |
| --- | ---: | ---: | ---: |
| 3 | −99.384 | +36.490 | 96 |
| 7 | −74.606 | +3.767 | 76 |
| 8 | −74.606 | +3.767 | 76 |

These assignments maximize the gap. [Minimizing the number of moved rows](RegistrationCount.md) gives a different result. The centimetre is a coordinate distance between synthetic records. The surface never moved.
