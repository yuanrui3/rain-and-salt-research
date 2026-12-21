# Can a normal-only objective improve lighting?

**The [primary test](RefinePlan.md) passed.** It required Area to beat both controls at 5 mm under each of two light groups on the analytic stamp at the original corner. No lighting information entered the encoder. All three streams used 672 bytes and the same reader.

Against Original, Area won 85 of 96 footprint comparisons. In 71 of those wins the centre error increased. Against Site, Area won 85 of 96 footprint comparisons. In 71 of those wins the centre error increased. These are related measurements on three versions of one stamp at eight seconds. No placement was selected for deployment.

![Change in error at the centre and over a footprint](refine.svg)

## Original analytic placement

Original uses the original palette indices. Site changes only the signed half-difference indices, minimizing a weighted sum of individual normal errors in the stamp response. Area also accounts for products between neighbouring errors. Each takes one pass over the same 442 scalar indices. The first column of numbers counts changes. All remaining columns show RMS errors multiplied by 1,000.

| Method | Changed | Endpoint normal | Point response normal | 5 mm response normal | Centre plane | Centre outside | 5 mm plane | 5 mm outside |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 0 | 2.389495 | 2.272701 | 2.141652 | 3.179711 | 1.600637 | 2.64407 | 1.280406 |
| Site | 0 | 2.389495 | 2.272701 | 2.141652 | 3.179711 | 1.600637 | 2.64407 | 1.280406 |
| Area | 128 | 4.121913 | 7.090975 | 2.064481 | 3.181794 | 1.62488 | 2.58755 | 1.257888 |

Point and endpoint normal errors use 221 sites. The averaged normal response and all lighting errors use 165 centres. For lighting, each texel is shaded before averaging. The three normal columns and the four lighting columns have different units.

## All placements

Each row compares Area with one control at 16 placements. W, T and L denote a smaller error, a tie within 1e−12 and a larger error in unscaled units. Trade counts a win at 5 mm accompanied by a loss at the centre.

| Material | Control | Lights | Centre W | T | L | 5 mm W | T | L | Trade |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| analytic | Original | plane | 0 | 0 | 16 | 13 | 0 | 3 | 13 |
| analytic | Original | outside | 4 | 0 | 12 | 15 | 0 | 1 | 11 |
| analytic | Site | plane | 0 | 0 | 16 | 13 | 0 | 3 | 13 |
| analytic | Site | outside | 4 | 0 | 12 | 15 | 0 | 1 | 11 |
| table | Original | plane | 3 | 0 | 13 | 16 | 0 | 0 | 13 |
| table | Original | outside | 2 | 0 | 14 | 13 | 0 | 3 | 11 |
| table | Site | plane | 3 | 0 | 13 | 16 | 0 | 0 | 13 |
| table | Site | outside | 2 | 0 | 14 | 13 | 0 | 3 | 11 |
| neural | Original | plane | 4 | 0 | 12 | 15 | 0 | 1 | 11 |
| neural | Original | outside | 1 | 0 | 15 | 13 | 0 | 3 | 12 |
| neural | Site | plane | 4 | 0 | 12 | 15 | 0 | 1 | 11 |
| neural | Site | outside | 1 | 0 | 15 | 13 | 0 | 3 | 12 |

The [archive](refine.txt) preserves raw measurements and paired decisions. We reproduced the 192 original lighting scores, checked the second decoder and verified that no bytes outside the permitted selector bits changed. This test does not measure encoding speed, hardware interpolation or perceived detail. It does not alter the earlier comparison with Chart.

Run `python -B hodge/refine_score.py` and `python -B hodge/test_refine_report.py`.
