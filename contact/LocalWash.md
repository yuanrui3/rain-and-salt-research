# One site with a different wash history

Allowing a single unknown exception to a [common wash sequence](SharedWash.md) raises the minimum for a 64-site response tile from 1,435 to **1,442 bits**. Storing the exceptional site's label and its independent 25-bit response alongside a 63-site shared rank takes 1,443 bits. Both exception formats occupy 181 bytes after padding. The one-bit advantage of an optimal joint code therefore disappears for independently byte-aligned tiles of this size.

| Sites | Shared bits | One exception | Explicit site label and ranks | Independent bits |
|---|---:|---:|---:|---:|
| 1 | 25 | 25 | 25 | 25 |
| 2 | 46 | 49 | 51 | 49 |
| 3 | 68 | 72 | 73 | 73 |
| 4 | 90 | 94 | 95 | 97 |
| 8 | 180 | 184 | 185 | 194 |
| 16 | 359 | 364 | 366 | 388 |
| 64 | 1,435 | 1,442 | 1,443 | 1,551 |

## Count the functions once

Call a site active if it has at least two jumps. Its stride reveals its product of divisors. A tile qualifies exactly when removing at most one active site leaves a single product or no active sites. Counting distinct products alone fails. Strides (1,1,2,2) require two exceptions, while (1,1,1,2) needs one.

Let B count common responses, sᵢ count active responses of product i, and S be the sum of sᵢ. Start with the shared tile count. To add tiles with exactly k active sites of two products, choose the k positions and multiply by B^(M−k) for the other sites. The remaining factor is

- For k = 2, sum sᵢ(S−sᵢ) over i. The first active position determines i.
- For k ≥ 3, sum k sᵢ^(k−1)(S−sᵢ) over i. The majority determines i.

Alternatively, designate the exceptional position first. Add M times the sum over i of ((B+sᵢ)^(M−1) − B^(M−1))(S−sᵢ). This counts each differing two-active-site tile twice. Subtract one copy of that case. Omitting this correction costs an extra bit at two sites in the byte-cap table. At the other reported sizes the rounded bit count conceals the counting mistake.

The [enumeration](local_wash.py) compares both formulas with literal triples at caps 3–6. For each first and second response, the code unions bit sets of possible third responses under each assignment of the free site. Membership agreed for every triple. See the [plan](LocalWashPlan.md) and [counts](local-wash.txt).

These statements concern integer response functions for every starting state. They neither identify the site that received a different wash nor estimate how often this happens. The [explicit format](LocalRecord.md) can designate any site when all responses share one sequence. [Combining intervals](LocalCompose.md) can require a second exception.
