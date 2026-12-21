# A signed change needs seven bits on this patch

**109 labels were necessary and sufficient** for each of the two registered materials. The same rule worked for both. Discard the lowest bit of the frost byte and restore it as zero when decoding. A fixed-width stream saves one byte per eight readings. Six bits cannot give the specified guarantee.

The [earlier test](Results.md) required eight bits because it demanded that each endpoint stay within half the allowed error in the difference. The seven-bit code fails that endpoint test. Its roughness errors point in the same direction, so subtracting two readings never adds their magnitudes. We checked this directly under the [follow-up protocol](SignedPlan.md) published after the endpoint results and before this calculation.

## Why fewer labels cannot work

Consider only the 109 even inputs from 0 through 216, all at full coverage. If any two receive the same label, the same decoder at the same sites produces zero difference for that pair. For every distinct pair the true difference exceeds the tolerance of 1/255 in at least one channel and site. Even the closest pair, inputs 0 and 2, differs by more than the tolerance in roughness at site 1. Six bits provide only 64 labels.

## Why seven bits suffice

The following values are multiplied by 1,000. The target is **3.921569** in these units. The first column must exceed it to establish the lower bound. The next two must stay below it to establish the upper bound. The final column is a check on a finite mask grid.

| Material | Closest even pair | Worst signed roughness error | Normal error bound | Largest normal error on grid |
|---|---:|---:|---:|---:|
| Neural | 4.206471 | 2.422180 | 1.169184 | 0.584592 |
| Analytic | 4.203969 | 2.422430 | 1.189417 | 0.594709 |

For each material the roughness residual at full coverage was zero at input 0 and reached its most negative value when 217 decoded to 216 at site 2. Varying coverage scales each residual toward zero. The worst error in a signed difference is the range of these residuals at a single site. The largest endpoint normal chord occurred at site 11 when 1 decoded to 0. Twice that chord bounds the signed normal error for all masks. See the [derivation and prior work](SignedMethods.md).

The [two calculations](signed.txt) agreed on every decision. We checked 5,886 distinct even pairs and 1,188,100 ordered pairs of inputs and masks at each of 16 sites per material. The latter used five coverage levels. The guarantee between those levels uses the [coverage argument](Coverage.md). Run `python frost-code/signed.py` and `python frost-code/test_signed_report.py` from the repository root.

## What the saving means

This is a finite numerical result for a fixed synthetic patch, phase and model. The code uses the same decoder independently for each reading. Each mask is preserved exactly. Every input pair is allowed. We did not test a joint code, a restricted set of storm histories or an error threshold chosen by viewers. The 12.5% saving for complete groups of eight applies only to the frost stream. It excludes coverage, weights, storage alignment and the physical state that [future updates require](Methods.md). No game build was measured.
