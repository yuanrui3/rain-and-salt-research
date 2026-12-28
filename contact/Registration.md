# Equal depths do not identify a site

[Plan](RegistrationPlan.md) · [Scores and ranges](registration.txt) · [Calculation](registration.py) · [Checks](test_registration.py)

In the [synthetic stamp experiment](README.md), each of 221 sites has an omitted depth and a stamped depth. We grouped sites with identical depth pairs. In each group we advanced the stamped rows by one position in site order, carrying the prediction and target together. This preserves every depth, every support label and the mean endpoint errors. It changes which two residuals are subtracted when estimating the stamp response.

Neural action errors in millionths of roughness and normal vector distance follow.

| Second | Registered roughness | Cyclic roughness | Registered normal | Cyclic normal |
| --- | ---: | ---: | ---: | ---: |
| 2 | 0.0 | 255.9 | 0.0 | 312.7 |
| 8 | 154.1 | 314.1 | 241.6 | 407.2 |
| 12 | 67.0 | 67.0 | 116.6 | 116.6 |

The mismatch created an error before the stamp. At eight seconds both errors increased. At twelve seconds every omitted site was dry with zero residual. Reordering the stamped residuals could no longer change the mean of their lengths. All methods had zero action error at fourteen and sixteen seconds. Restoring the stamped site IDs recovered the input arrays exactly.

The cyclic mismatch reversed **no strict ranking**. The [common assignment test](RegistrationRank.md) asks whether another order could. The separate channel ranges in the score file optimize each error independently, so their endpoints need not share an assignment. All optima use exact integer sums of the stored binary64 distances. These are constructed linkage mistakes. We have no evidence they occur in a deployed renderer.
