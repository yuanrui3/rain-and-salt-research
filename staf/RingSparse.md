# One reading can reverse the inferred weather order

On synthetic surface 1 the reference material follows weather order AB with four updates. All 80 nominal codes identify the order correctly. Change **only the overhead reading at site 5**, leaving the other 79 untouched, and the nearest-template decoder selects BA.

| Overhead reading at site 5 | AB template distances | BA template distances | Selected history |
|---|---|---|---|
| 204 | 1, 0, 1 | 2, 3, 3 | AB |
| 201 | 3, 3, 3 | 2, 3, 3 | BA |

The distances are maximum absolute code differences, with templates in one-step, four-step and continuous order. A [scalar reconstruction](test_ring_single.py) computes the nominal reading as about 203.524 in code units. Decreasing the linear signal by 1% gives 201.489. Rounding each value separately produces a three-code change. Both values fit the same AB observation model. The [attainable-set decoder](RingBoxDecode.md) retains the correct answer.

## How many readings have to change?

Each row covers 96 panels under five lights. The columns count the minimum number of changed codes required to force a strict wrong decision. A tie does not count.

| Actual → bank | One | Two | Seven | Nine | Ten | Impossible |
|---|---:|---:|---:|---:|---:|---:|
| Reference → reference | 14 | 2 | 1 | 2 | 1 | 76 |
| Reference → neural | 14 | 2 | 1 | 2 | 1 | 76 |
| Neural → reference | 13 | 2 | 1 | 3 | 0 | 77 |
| Neural → neural | 12 | 3 | 1 | 3 | 0 | 77 |

Every panel reversible by a single reading admitted a single vertical change. Holding the side lights fixed and changing more vertical readings added no further strict failures.

For an opposing template at distance at most r, a strict error requires every correct template to differ by more than r somewhere. Sweep coordinates while tracking the subset already excluded. Keep the least costly partial edits per subset. The remaining coordinates are independent, so a more expensive prefix cannot improve the result. Minimize over opposing templates and radii.

The [calculation](ring_sparse.py) tries single edits separately. For every finite multi-edit minimum, it checks an independent count by edit number. Each coordinate contributes a polynomial whose constant counts unchanged choices and whose linear coefficient counts changed choices. Multiply over coordinates and subtract the union of correct-order balls by inclusion-exclusion. The first positive coefficient over all opposing radii gives the minimum. The [full table](ring-sparse.txt) preserves the first single-edit example for each bank. The [plan](RingSparsePlan.md) asks about sensitivity to a measurement change. It does not estimate how often a physical sensor makes that error.

[One calibration setting](RingSharedLamp.md) can reverse several decisions simultaneously.
