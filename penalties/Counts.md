# How many changed bytes can cancel?

## Retrospective design

The [stage results](stages.txt), [branch counts](weather.txt), [omission results](exclusions.txt) and [precision comparison](Precision.md) are known. This analysis uses those released summaries alone. No new histories, predictions, scoring of storm groups, choice of thresholds or changes to prior decisions. Fix the checks before calculating the integer totals.

## Quantities

For each pair let a and b denote late minus early changes in the wet-first and dry-first frost codes. The input to this test is the integer code **before coverage**. For the lower and higher weights separately, reconstruct the sum E of (a−b)² from the reported root mean square of the byte input drift. Multiply its square by the pair count and 255². Do this for the full set and the omission of pair 30. Allow absolute RMS uncertainty of 10⁻¹² around each printed value. Require a unique nonnegative integer per interval and a perfect square difference for the omitted pair.

Compare these totals with the corresponding continuous values on the same code scale. Bound the omitted pair's absolute continuous contrast by subtracting the two total intervals before taking a square root. Report what portion of the difference in total squared drift between weights comes from that pair, separately for both representations. Do not infer signs of individual drift values from their squares.

## Partial identification

Use only the number of pairs, total changed branches C in the full records, E, and the omitted pair's squared contrast. Find sharp minimum and maximum counts of pairs with nonzero signed input drift and of pairs with a = b ≠ 0. Check whether changes of at most one code on each branch could match the summaries. State explicitly when larger changes are necessary. Bounds concern the integer summaries alone, without imposing additional physical constraints.

Use independent checks by enumerating partitions of the remaining energy into positive squares and by reachable states from possible pair contributions. Include the omitted pair in both. Require agreement of feasible extrema, compare to exhaustive short records and reject inconsistent inputs. Verify the reconstruction also by searching for RMS values on the integer grid. Preserve any failure.

Relate these results to the existing signed residual decomposition. The fixed-offset totals cannot establish robustness to moving the quantization thresholds. Do not attribute errors after coverage or neural evaluation directly to cancellation of the raw codes.
