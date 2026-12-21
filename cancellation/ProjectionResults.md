# What the published normal errors imply about opposing projections

We projected the forecast error and the additional material error onto the same uniformly chosen direction in a mathematical calculation. The event of interest is that one projection is strictly positive while the other is strictly negative. We can bound how frequently this must occur using the [published averages](results.txt) alone.

The sampling unit is a uniformly chosen synthetic night, one of its 64 registered points and a direction. Each row uses the same 512 training nights. Replay steps and materials are repeated analyses. WeatherFlag has weather and order. Combined also receives a four-bit frost reading at arrival.

## Lower bounds on probability

The final two columns are separate lower bounds on the same probability, rounded down to 0.01 percentage point. The true probability may be larger than either bound. These numbers cannot rank the actual frequencies.

| Replay | Predictor | Material | Mean projected overlap | Fraction of projected material error | Elementary bound | Angular bound |
|---|---|---|---|---|---:|---:|
| 2 s | WeatherFlag | table | [0.00021547, 0.00021548] | [0.48334022, 0.48334023] | 6.83% | 8.60% |
| 2 s | WeatherFlag | neural | [0.00028679, 0.00028680] | [0.47473424, 0.47473425] | 12.18% | 15.34% |
| 2 s | Combined | table | [0.00019719, 0.00019720] | [0.46756320, 0.46756321] | 6.32% | 7.96% |
| 2 s | Combined | neural | [0.00025892, 0.00025893] | [0.43794424, 0.43794425] | 10.01% | 12.61% |
| 10 s | WeatherFlag | table | [0.00021668, 0.00021669] | [0.48405752, 0.48405753] | 6.85% | 8.63% |
| 10 s | WeatherFlag | neural | [0.00028830, 0.00028831] | [0.47494743, 0.47494744] | 12.16% | 15.32% |
| 10 s | Combined | table | [0.00020060, 0.00020061] | [0.47204643, 0.47204644] | 6.48% | 8.17% |
| 10 s | Combined | neural | [0.00026363, 0.00026364] | [0.44261522, 0.44261523] | 10.30% | 12.98% |

## Why the fraction differs from a frequency

On opposing projections the overlap is the smaller magnitude. Elsewhere it is zero. The fraction divides mean overlap by mean absolute projected material error. Above half, adding the material error reduces mean vector length. Below half it increases that length. This gives the following classifications after allowing for printing precision.

* Mean length increases in 8 comparisons.
* Mean length decreases in 0 comparisons.
* The threshold remains unresolved in 0 comparisons.

The intervals enclose rounding of the archived inputs only. The [calculation](ProjectionPlan.md) uses the angle between two residual vectors. It makes no assumption about the illumination of a rendered surface. Opposing signs alone do not establish an improvement because the second projection can overshoot the first.

Run `python -B cancellation/projection_report.py` to reproduce these tables. The [input audit](figure.py) independently checks the archived signs, squared errors and night counts.
