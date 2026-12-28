# How many wrong links can change the result?

[Plan](RegistrationCountPlan.md) · [Bounds and witnesses](registration-count.txt) · [Calculation](registration_count.py) · [Independent checks](test_registration_count.py)

With [one-step moves](RegistrationRadius.md) and unchanged depth pairs, the minimum was **32 of 221 sites at 3 seconds** and **40 at both 7 and 8 seconds**. A single adjacent swap cannot reverse these comparisons.

We charged a positive penalty for each moved row. If the best penalized total gap is B at price p, any assignment moving k rows has mean gap at most (B + pk) / 221. We checked that bound with row and column potentials on allowed links. Since every adjacent move switches checkerboard colour, a permutation moves an even number of rows. At two fewer moves than the reported minimum the upper bound failed the strict threshold. At the minimum an explicit permutation passed it. The two times with the same depths gave the same result.

The practical check is to join on a unique site ID and reject duplicate, missing or foreign IDs before computing contrasts. A histogram or even the full ordered pair of depths at every site can pass despite the mismatch. These counts concern this synthetic grid and adversarial assignments only.

[Can one wrong linkage persist across times?](RegistrationTrace.md)
