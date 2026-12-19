# What can one random crossing tell us about uncertainty?

The [four-cell design](Crossing.md) has an unbiased mean for a fixed finite set of surfaces. A single draw per night cannot give a universally unbiased estimate of its own randomization variance from those cells. Here is a check specific to this design, followed by a way to measure this uncertainty with a second draw.

## Why the mean and variance differ

Hold one night and its original cell fixed. Let Z be the proposed weighted score. Choose two alternative phases at the original grid and call their two cell values x and y. They can never appear together. The expectation of any statistic using only the four observed values is therefore a sum of separate functions of x and y with the remaining cells fixed. Its mixed difference between x,y in {0,1} is zero.

The same restriction holds for E[Z²]. But the full mean μ gives x and y weight 1/16 each. In Var(Z) = E[Z²] − μ² the mixed difference is −2/16² = −1/128. Thus no such statistic can be unbiased for every possible response table. The argument applies even if different nights use independent draws, since the unobserved cells of one night can vary while every other night remains fixed. It does not preclude bounds or estimators with extra modeling assumptions.

## Independent repetition

Take two independent draws with replacement from the same nine possibilities per night. Each draw uses the same original cell, and any repeated cell may reuse its value if evaluation is deterministic. Keep all comparisons paired and include coincident draws. For draw scores A and B use

    paired estimate = (A+B)/2
    estimated variance of that estimate = (A−B)²/4.

Each draw has mean μ and variance V. Independence gives E[(A−B)²] = 2V, so the second expression has mean V/2, exactly the variance of the paired estimate. For an equal average over N fixed nights using independent randomizations, sum the night variance estimates and divide by N². This does not include uncertainty from selecting nights, fitting models or changing the calibration.

Two draws request at most seven distinct cells per night, including the shared original. On average they share an additional 1/3 + 1/3 + 1/9 cells, giving 56/9 distinct cells in total. Wall time depends on the evaluation cost of each combination. If the costs are small, evaluating all 16 eliminates this source of uncertainty altogether.

## Exact verification

For every possible anchor, compare the coefficient matrices of the two quadratic forms by enumerating all ordered draw pairs including the diagonal. Use integer arithmetic before division and check the mean cost by counting the union of the selected cells. No observed responses or simulated surface values are required. This is a design calculation only.

Run `python -B availability/variance.py` for the [check](variance.py) and [report](variance.txt). Across all 16 anchors, the 4,096 matrix entries agreed exactly. Of 81 ordered pairs per anchor, nine require four distinct cells, 36 require six, and 36 require seven.
