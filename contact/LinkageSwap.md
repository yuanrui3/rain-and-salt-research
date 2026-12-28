# A fixed permutation of 44 rows suffices

[Plan](LinkageSwapPlan.md) · [Winning order](linkage-swap.txt) · [Search](linkage_swap.py) · [Direct replay](test_linkage_swap.py)

Starting with the 15% mixture, exchange the assigned stamped rows at omitted indices 61 and 62, then 85 and 98. Indices start at zero. Each exchange preserves all nine depth pairs and the one-centimetre limit. We checked the final permutation directly against both methods’ material predictions and references.

The table minus neural normal error became +0.299 millionths at three seconds and +0.020 millionths at seven and eight seconds. These tiny gaps exceed the specified threshold. The permutation moves **44 of 221 rows**, matching the [lower bound](Linkage.md). The search checked 42,014 distinct candidates before it stopped.

This is a deliberately selected mistake on synthetic data. No visual preference follows from the sign of these differences. We next tested whether a [pre-stamp correction](LinkageAnchor.md) could protect the comparison.
