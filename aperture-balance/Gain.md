# What if the two snow views have different calibration errors?

At a **hypothetical 2% calibration allowance per view**, the nominal point-ray test still rules out a simultaneous fit to all three specimens. Yet two specimens individually admit a fit. The first specimen alone prevents joint agreement. At a symmetric 2.05° aperture the joint answer at that allowance is unresolved. These conclusions concern one selected pair of reported readings per specimen.

## What was measured

[Dumont et al., §§2.1, 2.3 and 3.2](https://tc.copernicus.org/articles/15/3921/2021/) used a separate Spectralon reference in the visible band. Their reciprocity comparison raised concerns about illumination at 60° incidence. The authors propose extra illumination from the sample holder as a possible cause. Our test uses 30° incidence. Its second viewing zenith is 70° and its relative azimuth is 60°. Neither angle is the incidence angle. The authors mostly interpret bands above 800 nm, while this retrospective check uses 700 nm.

The [instrument description, §5.1](https://acp.copernicus.org/articles/10/2507/2010/acp-10-2507-2010.pdf#page=5) describes calibration against a reference. That procedure is independent of our later shader comparison. It does not supply a bound on differential error between these two readings. The full optical campaigns took 41, 45 and 94 hours respectively. Those durations do not give the time separation of this pair. Neither matched microscopic footprints nor a constant material state follow from the nominal directions.

## A shared correction

Keep the [original geometry](../cross-view/Results.md), [aperture bounds](../aperture-balance/Results.md) and [5% tolerance after correction](GainPlan.md). Multiply readings A and B by factors between 1−e and 1+e. Use the same factors across specimens. Only their ratio D = factor B / factor A matters. Equal factors cancel. Allow kernels and material parameters to vary by specimen. This asks how much additional freedom could remove a discrepancy. Counting the same calibration uncertainty again within the 5% would overstate the freedom.

Write R for a specimen’s measured A/B and K = 1.05/0.95. The allowed model ratio lies in [R/(DK), RK/D]. If U bounds all possible model ratios above, we need D ≥ max R/(KU), taking the maximum across specimens. With the constructive lower bound L on the maximum ratio, replace U by L for a sufficient test. Adding diffuse reflection continuously fills ratios from 1 to L. We check D ≤ min R × K for this construction. The least required correction budget for either calculation is (d−1)/(d+1), where d is the larger of 1 and the corresponding lower limit on D.

## Results

The first column gives the allowed unmatched detector weight at a half-angle of 2.05°, except for the point-ray control. Bounds on minimum e are percentages rounded outward. **E** means excluded, **F** means a fit exists for this pair and **?** means unresolved. Each cell gives the joint result followed by S1, S2 and S3 evaluated separately.

| Limit | Lower % | Upper % | 0% | 1% | 2% |
|---|---:|---:|---|---|---|
| point | 2.293 | 2.294 | E / EEE | E / EEE | E / EFF |
| 0 | 1.843 | 2.294 | E / EEE | E / EE? | ? / ?FF |
| 1/10 | 1.423 | 2.294 | E / EEE | E / EE? | ? / ?FF |
| 1/4 | 0.795 | 2.294 | E / EE? | ? / ??? | ? / ?FF |
| 1/2 | 0.000 | 1.717 | ? / ??? | ? / ??F | F / FFF |
| 3/4 | 0.000 | 0.661 | ? / ??F | F / FFF | F / FFF |
| 1 | 0.000 | 0.000 | F / FFF | F / FFF | F / FFF |

At 1% with equal opposite weights, S1 and S2 still individually exclude the model. S3 is unresolved. With unrestricted weights a joint fit was already possible without calibration changes. No decision identifies the detector, validates a snow shader or tests new observations.

Run `python -B aperture-balance/test_gain.py` for the [independent interval check](test_gain.py) and `python -B aperture-balance/gain.py` for the [table](gain.py). We transformed previously published bounds derived from [Dumont et al. (2021), PANGAEA](https://doi.pangaea.de/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [source attribution and processing](../cross-view/Results.md#reproduction).
