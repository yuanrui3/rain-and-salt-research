# What the 24 favorable means establish

In the existing synthetic lookup comparison, a fitted table has smaller sample means than the network for four metrics, three sources of physical state and two weather groups. For 22 of these 24 comparisons the lower end of the paired 95% interval is also positive when subtracting table error from neural error. Both exceptions occur with the streaming estimate on longer nights.

| Error in signed effect | Neural minus table mean | Paired 95% interval |
|---|---:|---:|
| Weather order | +0.00002281 | [−0.00002711, +0.00007436] |
| Idling versus parking | +0.00000543 | [−0.00001876, +0.00003067] |

Neither interval establishes equivalence. The outcomes share histories and inputs. Counting favorable signs is descriptive and supplies no familywise or independent-trials inference. The published decision to keep both alternatives and withhold a neural advantage claim stands.

## Independent calculation

We reused the original synthetic surface calculations, state histories, synthetic calibration procedure, surface phases and bootstrap seed. The alternative scorer forms the signed weather-order contrast after idling and the signed idling-minus-parking contrast for each order before taking absolute prediction errors. It computes the angle of unit normals by atan2 of cross-product length and dot product. It then applies each bootstrap sample as counts of entire nights divided by 128. The neural and table means are formed separately with the same count matrix.

For 5,000 sorted values indexed from zero, the 2.5th percentile is 39/40 of the way from rank 124 to 125. The 97.5th percentile is 1/40 of the way from rank 4874 to 4875. All 72 numbers, including 24 means and both limits for each, agree with the eight-decimal archive to within the check tolerance of 5.01 × 10⁻⁹. This checks pairing and reduction on the published inputs. It shares the material and training code, and provides no new weather sample or independent calibration.

For a polarity control, set the first order's parked and idle values to 1/4 and 3/4, the second's to 1/2 and 3/8. Replace every value by its complement on half the sites only. The correct order and heater errors average 3/8 and 5/16. Comparing only effect magnitudes would incorrectly give zero for both. Both scorers pass. A separate interpolation control checks the first and last knots and a point 40% of the way through the interval from knot 7 to knot 8. The archive checks reject a missing block and swapped limits.

## Reproduction

This retrospective check started from the known directions and intervals in the [published report](results.txt). From the repository root run `python -B lookup/table_pairs.py` and `python -B lookup/check_table_pair_text.py` with NumPy and assertions enabled. The calculations use the original [training and evaluation functions](trial.py) with separate score and resampling arithmetic.
