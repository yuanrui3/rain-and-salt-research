# A constant depth difference can carry a changing roughness signal

The [known starting pair](FixedPair.md) begins at depths 128 and 127. With 16 recorded ticks and up to 16 future ticks, neither branch can reach a clipping boundary. The signed depth difference is always one. It takes zero bits of history to answer that question.

The roughness difference can still change. At the first eight-bit neural site, two possible endpoint pairs are (112, 111) and (115, 114). Their roughness differences are both one code. Every single next tick still gives the same answer for both histories. Two upward ticks give **zero and one**. A saved current contrast cannot answer this later question.

**The primary criterion failed.** Only 5 of 16 neural sites at eight bits distinguish every past displacement by the 16-tick horizon. The [plan](InteriorPlan.md) required more than eight. At twelve bits, 15 sites do. The analytic control also changes from 6 to 12 sites. These are exact code comparisons on existing synthetic tables. They do not measure what a player can see.

## Why the query is local

Each tick adds −1, 0 or 1 to both depths, clipping to [0,255]. The 16 past ticks leave the lower depth at any integer j from 111 through 143. For each table F let D(j) = F(j+1) − F(j). A future sequence of at most h ticks produces a displacement k between −h and h. Every such displacement can occur. There is no clipping in this test, so the answer is D(j+k), independent of the route to that displacement.

Two histories therefore give identical answers exactly when their contiguous windows of 2h+1 adjacent differences agree. Each distinct window needs one label. This simplification relies on staying away from the boundaries. [Near a boundary](Horizon.md), a change of direction can distinguish histories that monotone motion cannot.

## How many labels are needed?

We reuse the [published decoder protocol](ShadedPlan.md) at phase 100. Each site has a separate known table. We round each roughness to the nearest output code with half steps rounded up, then subtract. Each entry below gives the minimum, median and maximum class counts across 16 sites, followed in parentheses by the number of sites reaching all 33 classes. The decoder knows the initial pair, site and horizon. A record with 33 classes needs six fixed-width bits. A record with one class needs none.

| Table | Bits | Now | Four ticks | Five ticks | Sixteen ticks |
|---|---:|---|---|---|---|
| neural | 8 | 2, 2, 2 (0) | 3, 10, 12 (0) | 3, 12, 17 (0) | 3, 31.5, 33 (5) |
| neural | 12 | 2, 2, 3 (0) | 10, 19, 31 (0) | 12, 22.5, 33 (4) | 30, 33, 33 (15) |
| analytic | 8 | 2, 2, 2 (0) | 2, 10, 10 (0) | 3, 12, 13 (0) | 3, 29.5, 33 (6) |
| analytic | 12 | 2, 2, 3 (0) | 10, 18, 33 (2) | 12, 21.5, 33 (2) | 26, 33, 33 (12) |
| base | 8 | 2, 2, 2 (0) | 10, 10, 10 (0) | 12, 12, 12 (0) | 31, 31, 31 (0) |
| base | 12 | 2, 2, 2 (0) | 4, 4, 4 (0) | 4, 4, 4 (0) | 20, 20, 20 (0) |

The identity and exact unrounded affine controls have one class throughout. The rounded base has 31 classes at eight bits but just 20 at twelve bits at the longest horizon. More output precision need not create more distinct difference patterns. A retrospective check of the exact linear base gives a twelve-bit step of 5733/850 codes. From edge 106 through edge 148 the rounded increments repeat every four entries. The five-tick windows stay within this span, explaining the four classes. Longer windows reach breaks in the pattern.

## First horizon with all 33 classes

The entries follow the original site order, indexed 0 through 15. A dash means the site did not reach 33 within 16 ticks.

| Table | Bits | First horizon by site |
|---|---:|---|
| neural | 8 | 12, –, 12, –, –, –, –, –, –, 13, 12, –, –, 11, –, – |
| neural | 12 | 10, 15, 5, 10, 11, 16, –, 13, 16, 7, 5, 10, 7, 5, 5, 10 |
| analytic | 8 | 14, –, –, 10, –, –, –, –, –, –, 14, 15, –, 14, 14, – |
| analytic | 12 | 11, –, 4, 12, 9, –, 14, –, –, 7, 6, 7, 6, 6, 4, 9 |
| base | 8 | –, –, –, –, –, –, –, –, –, –, –, –, –, –, –, – |
| base | 12 | –, –, –, –, –, –, –, –, –, –, –, –, –, –, –, – |

## Checks

Run `python -B contact/test_interior.py`. The [window method](interior.py) compares adjacent differences. The [independent check](test_interior.py) enumerates clipped pairs and refines their labels by the three possible next ticks, comparing full partitions at every horizon. It also checks rounding with decimal arithmetic, the example above and the unrounded controls. All methods reuse the same 16 positions. No new weather, contact data or fitted model enters this comparison.

A [joint check](Panel.md) asks how many sites together separate the common displacements.
