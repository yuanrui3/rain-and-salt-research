# Can nine measured snow sweeps share one angular curve?

The [cross-view test](../cross-view/Results.md) ruled out a particular flat material at 5% despite good within-sweep agreement. How much freedom do the measurements require if we drop that physical law? Test an empirical table decoder. For each viewing zenith and specimen, save a baseline and a nonnegative gain. Share one nondecreasing seven-entry azimuth curve across rows. Its endpoints are fixed to zero and one. This uses 23 real scalars for 63 red readings, before quantization, indexing or any decoder. It gives no estimate for packaged game size.

## Fixed comparison

Reuse only the nine previously studied complete 700 nm rows from [Dumont et al.](../snow-angle/Plan.md), S1 through S3 at viewing zeniths 45°, 60° and 70°. Keep the original 30° illumination, seven azimuths from 0° through 180° and the three missing 30° sweeps excluded. This is a retrospective compression diagnostic. These rows were already inspected. No generalization test or new samples.

Primary question. Can every decoded reading lie within 1% of its printed value? Report the same decision at 2% and 5%, including equality. Compare a shared shape per specimen (33 scalars), independent monotone rows (63) and constants per row (9). Report every specimen for the per-specimen test. Constants and independent curves use the published exact bounds. If pooling fails while every specimen passes, variation between specimens matters for this representation. Failure within a specimen would already rule out pooling. A pass only describes seven sampled directions. No assumption of physical reciprocity, interpolation quality, instrumental accuracy or temporal stability follows.

## Exact decision

For a tolerance t and reading y use bounds L=(1−t)y, U=(1+t)y. A row admitting a constant can be removed and decoded with zero gain and the harmonic mean of its smallest and largest readings. If all rows disappear, any normalized monotone curve works. Otherwise, seek a shared curve q starting at zero, with six nonnegative increments and final value at most one. For each remaining row introduce nonnegative a and b and impose

    L a ≤ b + q[j] ≤ U a

at every direction. Maximize the sum of the increments. The zero solution permits a slack basis. Any positive objective forces every a positive by the last upper bound. Scaling all variables by the reciprocal objective gives an endpoint of one. The row baseline is then b/a and gain is 1/a in the scaled variables. Conversely every feasible positive-gain decoder supplies a=1/gain and b=baseline/gain. Therefore the optimum is exactly zero or one.

Require exact rational primal reconstructions, or a nonnegative linear combination of inequalities bounding the objective by zero. Independently check the decoded rows or the dual coefficients without simplex pivots. Exercise compatible and incompatible shapes, constant rows, exact ties and damaged witnesses on invented data before scoring. Preserve any inconclusive case. Report numerical feasibility separately from representation cost. No inference about a neural model or a rendering improvement.

## Does the decoder still work with a finite payload?

For each passing pooled or specimen group, also try the rational simplex decoder from the same solver at 90% of the stated tolerance, leaving room for rounding. If infeasible there, use the original passing decoder. Use the fixed input order S1 through S3, ascending zenith then azimuth, upper inequality before lower, increments before interleaved scale and offset variables, slack basis and Bland's rule. Preserve both the original decision and the rounded result. A failed rounded witness does not exclude other encodings.

Store five interior values per curve, then each baseline and gain, as little-endian IEEE binary16. Convert rational values through Python binary64 then pack to binary16. Read the bytes back and check exact products and sums of their dyadic values against the original bounds. Record overflow or error, including any threshold failure. Compare direct binary16 storage of all readings. The payloads are 46, 66 and 126 bytes respectively for pooled, per-specimen and direct storage when all required groups have encodings. Assume the same fixed grid and implicit row order. No headers, platform alignment, decoder cost, filtering, GPU arithmetic or transfer rate included. Report the maximum relative error for every representable trial.
