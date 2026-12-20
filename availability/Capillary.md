# A fitted snow parameter can carry the final image

[Lombardo et al. (2025), §§2.5–2.9](https://doi.org/10.5194/tc-19-4437-2025) used neutron radiography to study water rising into snow. Their [EnviDat catalogue](https://www.envidat.ch/metadata/capillary-rise-rise-experiments-in-snow-using-neutron-radiography) lists videos and files for fitting a flow model. We asked whether one could reuse the fitted parameters to forecast the same experiment from its first image. The original work conducted inverse fitting. The forecasting question is ours.

## Where does the last image enter?

In §2.8 the authors fit a water retention curve to a profile derived from the final image. In §2.9 they hold parameters of that curve fixed while fitting hydraulic conductivity, with observations at ten heights and eleven times. They report a parameter adjustment for one column to obtain convergence. Treat each column as a unit. The numerical observation nodes do not represent independent specimens.

Even refitting conductivity on the first observation would keep the path from the final image through the retention curve. This issue is separate from any smoothing of displayed flow rates. The [timing checker](evidence.py) gives the following answers for the dependencies in the [audit](capillary.py). The time indices represent order only.

| What the predictor receives in addition to the starting profile | Can it forecast this column from the start? |
|---|---|
| The column's final-image retention fit | No |
| Conductivity estimated using that fit and later profiles | No |
| Conductivity refitted on early data with that same retention fit | No |
| Parameters fixed on independent columns before this run | Timing permits the comparison |

The last two rows are proposed controls. Passing the timing test does not establish transfer across snow types. Parameter selection, convergence fixes and region selection must also use only allowed observations. A separate fit requires independent specimens and evidence of when that fit became available.

## Which part of a profile can we compare?

From Eqs. 7–8, absorb the path length and attenuation coefficients into a scaled optical density y and a dry contribution b. Then the inferred liquid fraction at a site is y − b. This assumes constant coefficients and path length. A mistaken **constant** b biases the level but cancels in a change at the same site. This matters because the study reports some snow already contained water in three of the four initial images. It uses one dry density across a vertical profile and a separate first-image value per pixel for two-dimensional images. Keep the two constructions separate.

Let p and q be normalized nonnegative spatial weights at the first and second time respectively. For a fixed vector b the inferred change is

    q · (y₁ − b) − p · (y₀ − b)
      = q · y₁ − p · y₀ + (p − q) · b.

The final term vanishes for common weights, or for a spatially constant b even when the weights change. If b lies between l and u, the sharp bound on the absolute term is

    (u − l) × Σᵢ |pᵢ − qᵢ| / 2.

The positive and negative weight differences have equal mass. Set b to u on the positive differences and l on the negative ones to attain the upper bound. Swap the assignments for the lower bound. This isolates the offset term. If the sampled area moves, the raw signal difference itself can also change. The bound does not correct that error.

For example, suppose the scaled signal rises uniformly from 0.20 to 0.25. Use only the first of two sites at the start and only the second at the end. With offsets 0 and 0.10 the inferred change is −0.05 despite a raw increase of 0.05. With **fixed** support, a physical increase of 0.05 in dry attenuation on that same scale could instead explain the entire increase without a change in liquid water. The calculation does not rule out densification, changes to the optical path or instrument drift. Clipping and nonlinear shading can also break the cancellation.

Even the preferred predictor can change. At one fixed ray let the first measurement contain 0.10 solid contribution and 0.10 liquid contribution. The same second reading of 0.25 can come from either component increasing by 0.05. A predictor of a 0.05 liquid increase wins in the first case below and a persistence model wins in the second.

| Second solid contribution | Second liquid contribution | Squared loss of persistence minus squared loss of predicting +0.05 |
|---:|---:|---:|
| 0.10 | 0.15 | +0.0025 |
| 0.15 | 0.10 | −0.0025 |

These are invented decompositions of the linear measurement equation. They illustrate why a bound on solid change is needed before attributing the observed change to liquid water. Write δ for the solid change on the same scale. The true liquid increment is 0.05 − δ, so the loss gap is 0.1 × (0.025 − δ). A strict win for the increase predictor throughout a closed interval of plausible δ requires its upper endpoint to be below 0.025. The reverse ranking requires the lower endpoint to exceed 0.025. The check includes this tie and 25 values on each side. This threshold applies only to the stated readout and predictors.

## A narrower test

Before opening an experimental sequence, verify the existence of timestamped profiles, their spatial weights, calibration dependencies, the acquisition intervals and an independent bound on changes in the solid contribution. If those checks succeed, freeze the forecast origin and evaluation times by clock. Compare a no-change forecast and an independently calibrated transport model on held-out columns. Report levels and signed changes separately with identical support. If only the fixed-baseline assumption is defensible, report changes in the reconstructed signal with that qualification. If timings or supports cannot be recovered, withhold the forecast comparison.

The documentation supports a retrospective inverse analysis. It does not by itself establish a forecast benchmark, a matched weather-order intervention or a registered normal and roughness measurement. No experimental archive files were used. Run `python availability/capillary.py` from the repository root for four dependency checks and 225 exact synthetic comparisons covering 25 weight pairs and nine offset pairs. See also the [scan timing audit](Smoothing.md).
