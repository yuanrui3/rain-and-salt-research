# Which update histories can a material distinguish?

In the [terminal contrast example](ContrastWindow.md) the observable was the integer state itself. Suppose a fixed table F instead maps that state to an integer roughness value at one registered site. A summary of a window f must recover F(f(x)) − F(f(y)) for every possible starting pair x,y. The table is known when encoding. Both branches receive the same prescribed increments.

## Count adjacent differences

Let D be the N successive differences of F. It suffices to answer the queries (j+1,j) because longer differences telescope. Two windows are distinguishable precisely when their vectors of adjacent answers differ.

For the [full update](RecoveryWindow.md) with start s, low value l and width w, the answer vector consists of s zeros, w successive entries of D starting at l, then enough zeros to fill N positions. Discard any leading and trailing zeros in the selected block. A nonempty remainder is a contiguous word of D whose two ends are nonzero. Every such word of length k can occur at all N − k + 1 possible starts by choosing w = k. Two different words or placements give different vectors because the first and last nonzero entries identify their support.

Let B(k) count distinct length-k words with nonzero ends. Including the all-zero vector gives the exact label count

    1 + sum over k = 1,...,N of (N − k + 1) B(k).

For a constant table the count is one. A nonconstant affine table gives the [unshaded count](ContrastWindow.md). If the increments are all distinct and nonzero, the count reaches the larger value 1 + Σ k². A nonlinear observation can therefore expose the absolute output level that a state difference discarded.

Run `python contact/test_shaded_window.py`. The [implementation](shaded_window.py) counts words directly and independently counts only lengths beyond the longest prefix seen at earlier positions. The test compares both methods against explicit reachable maps for all 3,279 tables with up to seven entries in {0,1,2}, including flat and nonmonotone cases. It also checks constant, affine and quadratic tables at N = 255.

The [calibration protocol](ShadedPlan.md) fixes the decoder tables, rounding and decision rule before scoring.

In the [calibration results](ShadedResults.md), every eight-bit neural table required 18 to 21 bits for an exact answer at its site. The rounded base alone required 18 bits. Rounding a linear function can create irregular steps, so this increase over 15 bits does not identify a neural effect. At twelve-bit output, 14 of the 16 neural tables required 23 bits. No entry fell within the specified boundary margin. The [report check](test_shaded_report.py) recomputes the summaries using decimal rounding and distinct integer representations of the blocks.

The [continuation calculation](ShadedContinuation.md) asks what changes if the final observation can follow further shared updates.

The [joint observation argument](JointObservation.md) extends the scalar count to exact differences across multiple integer channels at a site.
