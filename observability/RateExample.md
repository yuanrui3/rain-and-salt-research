# Why an outer interval alone cannot establish a reversal

Consider four observations of one site at frost values (0,1,1,0). All reference and table normals point up. The neural predictions at the two middle cells are (0.6,0,0.8) and (−0.6,0,0.8). Its other two predictions point up. These are invented vectors for testing the [rate comparison](RatePlan.md).

With signs (−1,+1,+1,−1), the neural interaction is (0,0,−0.4) and the table interaction is zero. Their squared-error difference is 0.16. If the common unknown unit normal at frost 1 has height z, the difference becomes

    0.16 + 1.6 (z − 1).

The integrated angular bound from zero to full frost is about 0.317 radians. The Euclidean relaxation allows the vertical component to decrease by this amount. Even its intersection with the upper hemisphere's separate range permits a value below zero for the loss difference. A proposed path staying at the up vector gives the original positive result. The prescribed pair of bounds does not resolve the ranking.

Here a separate geometric observation settles the example. A unit vector starting at up and travelling less than 0.32 radians must have z ≥ cos(0.32). The loss difference therefore exceeds 0.078. The table remains preferable for every admissible path. This extra argument concerns the invented case only. The reported study uses the [fixed decision rule](RatePlan.md) throughout.

Run `python observability/test_rate_comparison.py` for this case and the scalar budget checks.
