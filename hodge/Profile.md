# A profile average loses the spacing of frost features

Two sampled profiles can have the same height histogram and differ by a factor of **70.35** in RMS slope. For one profile, put all low samples first and all high samples second. For the other, alternate low and high samples. Both have 4,950 samples. Only one interval in the first profile contains a step. All 4,949 intervals in the second do.

[Plan](ProfilePlan.md) · [Bounds](profile.py) · [Checks](test_profile.py) · [Values](profile.txt)

[Niroomand, §2.4.2.3, Eq. 2.3](https://harvest.usask.ca/bitstream/handle/10388/10692/NIROOMAND-DISSERTATION-2018.pdf) reports mean absolute deviation from average frost height, with 110 samples per millimetre along a 45 mm plate. We use only that sample count here. The two binary profiles are mathematical examples. Neither represents a measured trace.

## What to retain in a compressed surface

A height histogram captures neither where a transition occurs nor how often. For this one diagnostic, keeping the sum of squared adjacent differences as well as the histogram suffices to recover RMS slope. With independently encoded tiles, include the edges between tiles. A spatially registered normal still requires local direction and position. A profile along one line leaves the transverse slope unmeasured. Optical roughness requires its own reflectance calibration. Even [the complete signed slope histogram for every integer offset](Offsets.md) can miss a change in the local normals.

Even an ordering by amplitude can reverse. Halve the deviation of the alternating profile while leaving the step profile alone. At 4,950 samples its RMS slope relative to a flat surface is still over 35 times as large. No conclusion about visibility follows without physical spacing, scale, lighting and filtering.

## Sharp bounds with only mean absolute deviation known

Let x be the n centred heights with n ≥ 4, mean absolute deviation R > 0 and sample pitch d. Put E = Σ(xᵢ₊₁ − xᵢ)² over the n−1 open intervals. Then RMS slope is √(E/(n−1))/d. Write p = ⌊n/2⌋⌈n/2⌉ and B = 2p(2p+1)/(3n). The sharp bounds are

**n²R² / B ≤ E ≤ 3n²R² / 2.**

For the lower bound sort the heights. This cannot increase E. Every original jump crosses some gaps in the sorted sequence, its squared length covers the sum of their squared lengths, and every positive gap must be crossed at least once. Sorting preserves the mean and R.

Give the first k nonpositive heights sign −1 and the remaining positive heights sign +1, with zeros assigned to the first group. Subtract the average sign. Its inner product with the sorted heights is nR because the heights sum to zero. Writing each height as the first height plus its preceding gaps expresses nR as a weighted sum of gaps. The weight at gap i is the sum of centred signs to its right, namely 2 min(i(n−k), (n−i)k)/n.

The sum of squared weights is 2q(2q+1)/(3n), where q = k(n−k), by summing squares on the two sides of k. Its maximum is B. Cauchy–Schwarz gives the lower bound. For equality choose k = ⌊n/2⌋, make all gaps proportional to the corresponding weights and centre the resulting heights. Their inner product with the chosen sign vector is √(BE). It cannot exceed the sum of absolute heights, and the bound just proved says that sum cannot exceed √(BE). Equality follows for even and odd lengths alike. Rescale to the desired R.

For the upper bound the positive and negative masses are each M = nR/2. Every such profile is a convex combination of opposite spike pairs of magnitude M. Assign each pair the product of its two normalized masses. E is convex. Each spike contributes to at most two edges, and adjacency can add at most 2M² in cross terms. Two adjacent interior spikes attain 6M². An independent vertical offset can make all original heights nonnegative. Neither bound assumes a cap on slope or thickness.

## Checks

Run `python -B hodge/test_profile.py` and `python -B hodge/profile.py`. The tests enumerate signs without sorting, all pairs of opposite spikes, and all balanced binary arrangements through length 13. They verify both constructed extremizers in rational arithmetic at lengths 4 through 100, 4,950 and 4,951. The [table](profile.txt) gives RMS slope in units of R/d and the alternating-to-step ratio. The two binary arrangements are extremal only among permutations of their histogram.
