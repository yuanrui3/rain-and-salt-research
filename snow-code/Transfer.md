# Can a smaller table preserve evidence against a material?

**The 66-byte table preserves the exclusion for all three specimens at the nominal angles.** Even at the worst permitted decoding errors, the closest specimen would need at least 5.430% further adjustment to a reading. The 46-byte table fitted at 2% gives this guarantee for only two specimens. An open decision means the error bound alone cannot settle the question.

The [retrospective design](TransferPlan.md) fixes an earlier [pair of viewing angles](../cross-view/Results.md) at 700 nm. In each specimen the measured response A at 45° zenith and 0° relative azimuth exceeds B at 70° and 60°. Illumination is 30° from vertical. At these angles the flat isotropic GGX mixture with separable Smith masking, Schlick Fresnel and constant diffuse reflection requires A ≤ B. A table can encode a violation because it has separate baselines and gains at different viewing zeniths.

## Guaranteed discrepancy after decoding

Each entry gives a lower bound on the largest relative adjustment needed across the two decoded readings. A **yes** certifies that a 5% tolerance per decoded reading is insufficient. We round the percentage down and decide using exact fractions.

| Representation | S1 | S2 | S3 |
|---|---|---|---|
| Direct, 126 bytes | 7.255% yes | 6.953% yes | 6.397% yes |
| Per specimen, 66 bytes total | 6.289% yes | 5.987% yes | 5.430% yes |
| Pooled at 2%, 46 bytes | 5.467% yes | 5.164% yes | 4.607% open |
| Pooled at 5%, 46 bytes | 2.770% open | 2.466% open | 1.908% open |

The two pooled tables use the same byte count but different fitting tolerances. We use the [archived errors](scores.txt) and the [per-specimen search results](lattice.txt). The direct binary16 values load exactly into binary32. For each curve table we increase its error bound e to e + (1+e) × 2⁻²⁴ under the [specified binary32 operations](Decode.md). The bounds end before filtering or another conversion.

## Why the certificate works

Write d = (A−B)/(A+B) for the original discrepancy. For a relative decoding allowance u, the smallest ratio allowed by the two independent bounds comes from lowering A and raising B. Substitute A(1−u) and B(1+u) into the discrepancy. The result, clipped below at zero, is

    max(0, (d−u)/(1−du)).

If the two 5% intervals still do not meet in the required order, no member of the family can fit. For each open entry, these particular perturbations instead allow a constant diffuse value in both intervals. They need not occur together in the actual decoder. The test uses only a bound, without recovering individual decoded values.

## Limits of the comparison

Each of the following changes the question. With [unrestricted weights inside a 2.05° detector](../receiver/Results.md), the original pair admits a fit at 5% in every specimen. [Equal opposite weights](../aperture-balance/Results.md) restore all three exclusions. A [separate 2° tilt test](../normal-tilt/Results.md) with point rays admits all three pairs at 5%. A [calibration test](../aperture-balance/Gain.md) shares one correction per view across specimens. None of these allowances enters the compression calculation. A fitted angular table supplies no independent roughness measurement or evidence of realism at new viewpoints.

Run `python -B snow-code/transfer.py` for the [table](transfer.py) and `python -B snow-code/test_transfer.py` for the [interval check](test_transfer.py). Derived from [Dumont et al. (2021), PANGAEA](https://doi.pangaea.de/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [measurement selection and credit](../snow-angle/Results.md#verification-and-provenance). We transformed previously reported bounds without accessing new observations.
