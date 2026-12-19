# Isolate the cost of changing a weather response

A model can appear consistent by ignoring both histories. It can also predict their difference correctly while getting both endpoints wrong. The [planned experiment](Plan.md) asks whether increasing the cost of a schedule-dependent history response improves the signed difference **and** preserves absolute accuracy through a frozen material.

## What is verified

We implemented six ways of weighting four errors. Each quartet crosses two weather orders with early and late updates. The [earlier identity](../scope/README.md) separates common bias B, average history error H, average schedule error S and their interaction I.

| Comparison | What it controls |
|---|---|
| Endpoint, history, schedule, both | Measures how the two usual squared penalties overlap when added to endpoint supervision. |
| Both versus main | Holds the B, H and S weights at 1, 5 and 5. The weight on I rises from 1 to 9. |
| Both versus scaled | Matches the total weight at 20. Multiplying every main weight by 5/3 changes the influence of the fixed ridge penalty without changing the ratios within main. |

The [solver](objective.py) projects each quartet into four components. A [second calculation](verify.py) constructs differences directly and solves an augmented least-squares problem. Their quadratic forms agreed on a basis spanning all four cells. The two solvers agreed on a constructed regression with a duplicated input column. Consistently relabeling a pair preserved each fit. Swapping only the late labels changed the cost of a pure history error from 20 to 4 under main, demonstrating why pairing across schedules matters.

From the repository root run `python -B penalties/verify.py` for the [recorded checks](results.txt). These checks use small deterministic matrices. No weather example entered the new fits. The plan covers one correction after two physical updates on previously inspected training pairs. It leaves the original recurrent model unchanged. Whether any weighting improves thickness, roughness or shading normals remains open.
