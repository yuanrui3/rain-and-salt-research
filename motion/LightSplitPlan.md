# Does a new photograph supply a new lighting constraint?

## Before arithmetic

This design check concerns a fixed site, one camera and one channel with a fixed linear response to lamp intensities. Treat each lamp response as an unconstrained nonnegative real. Assume fixed scene and gain, subtracted black level, exact known patterns, no clipping and zero noise for the span test. Examine no photographs, fitted maps, benchmark scores or experimental groups. The limits of this model must accompany every result.

For three lamps take the seven nonempty binary patterns. Use all unordered sets of two distinct training patterns, then each remaining pattern once as a query. Treat row order as irrelevant. Classify each design by whether the query uses any lamp absent from training and whether its row lies in the rational span of training. Report the complete table, with every case retained. An unseen lamp must exclude span membership. The converse may fail. Do not infer statistical independence from linear independence.

For every in-span query produce exact signed coefficients. For each outside the span exhibit two nonnegative response triples agreeing on both training readings and differing on the query. Verify all witnesses by substitution. Independently check counts by classifying two-lamp sums and differences of binary rows or by a determinant test independent of the coefficient solver. Require a counterexample to treating every new photograph as a new linear constraint, and another to treating lamp reuse as sufficient for reconstructibility. If a witness fails, report the disagreement before drawing conclusions.

Separate exact redundancy from stability. For the in-span cases compute the maximum sum of absolute coefficients and verify sharpness for independent unit-bounded additive errors at the two training readings by checking all four corners. Do not include error at the target in this number. These are constructed examples and a design diagnostic only. Never infer the pattern rank of an actual rig from counts.
