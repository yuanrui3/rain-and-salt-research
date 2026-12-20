# What can a rainfall survey tell us about normal compression?

**A measured area ratio determines one normal error exactly.** It tells us the cost of replacing an entire height field by vertical normals, with a particular choice of weights. It does not tell us how much the normals changed at individual locations. Even knowing the full distribution of directions at both visits can miss that change.

## One quantity recoverable from the surveys

Use the [soil convention for T3D](https://eproceedings.uni-oldenburg.de/website/vol13_S1/13_S1_cierniewski1.pdf#page=2) and the [rainfall study, §2.4](https://doi.org/10.1029/2022EA002642). Let A be the horizontal footprint area, T the reconstructed area divided by A, n the upward unit normal of each facet and z the vertical unit vector. Assume a graph over the footprint without holes or overlaps. The normal and the area must refer to the same reconstruction, scale and projection. The integral of n · z over the surface is A because each tilted facet contributes its horizontal projection. Hence

    E(z) = (1/A) ∫ ‖n − z‖² dS = 2(T − 1).

Each facet is weighted by **true surface area**, then the total is divided by **horizontal area**. This is neither an average over texture pixels nor a squared angle. Dividing by true area instead gives 2(1 − 1/T), which cannot generally be converted from an average of T. A slope of the whole plot contributes to E(z) too.

### Reinterpreting the published errors

The [previous transfer study](Transfer.md) used reported area ratios from [Herodowicz-Mleczak et al. (2022), version 1](https://doi.org/10.5281/zenodo.7074990), CC BY 4.0. At each visit it averaged the three distinct measured pairs within a texture and preparation. Interpreting those as a tray average still requires complete coverage. No individual tray match is implied.

The identity is affine. The mean absolute error in predicting E(z) from a forecast of T is exactly twice the [reported absolute error in T](forecast.txt), including when averaging the three measurements first. The values below are a change of units and interpretation on 27 previously examined targets. They supply no additional evidence for the predictor.

| How the area ratio was predicted | Mean absolute error in the predicted cost of flattening |
|---|---:|
| Mean of other textures at target visit | 131/450 |
| Carry forward visit 4 | 677/1350 |
| Apply the other textures' change since visit 4 | 4/45 |
| Carry forward the most recent visit | 493/4050 |
| Apply the other textures' change since that visit | 119/2025 |

Retaining visit 4 and applying the change improves the pooled error over the other textures' mean. For sandy loam (SL) it worsens the error from 29/300 to 287/2700. One forecast of T below 1 produces a physically impossible negative predicted cost. We preserve it in the calculation. These figures measure **error in a prediction of a scalar cost**. They do not measure the cost itself or the discrepancy between two registered normal maps.

## Which direction should replace a patch?

Write F = (1/A) ∫ n dS. The same calculation for any constant unit direction m gives

    E(m) = 2(T − m · F).
    Best m = F / ‖F‖.     Minimum E = 2(T − ‖F‖).

The vertical component of F is 1. For a height graph its two horizontal components are the negatives of the mean slopes over the footprint. A single sloping plane and a symmetric ridge with slopes of magnitude 3/4 both have T = 5/4. Their optimal constant costs are 0 and 1/2 respectively. Both cost 1/2 if forced vertical. Thus a measured area ratio alone cannot certify the error of even the best one-direction approximation.

For nested patches, average T and F with **horizontal** area weights before normalizing. This yields the exact one-direction cost at every level. For horizontal area fractions pᵢ summing to 1, the reduction in cost from giving each child its own optimal direction is 2(Σᵢ pᵢ ‖Fᵢ‖ − ‖Σᵢ pᵢ Fᵢ‖). This is nonnegative by the triangle inequality. It requires no choice of optical model.

[Toksvig](https://www.gamedevs.org/uploads/mipmapping-normal-maps.pdf) uses the length of averaged normals to address highlight filtering. [Olano and Baker](https://userpages.cs.umbc.edu/olano/papers/lean/) retain directional information for filtering highlights. Here the surface weights are essential. A physically larger facet and a flatter one can cover equal horizontal areas. The identity does not determine specular width, visibility, occlusion or the roughness parameter of a shader.

## What disappears across a time skip?

Use the **same projected sites and weights** at both visits for a registered comparison. A two-sided ridge with slopes ±3/4 has normals (±3/5, 0, 4/5). At the next visit either retain it or turn it into a trough. A vertical shift can keep all heights nonnegative. Both outcomes have the same area ratio, height standard deviation and distribution of normals. The mean squared change at matched sites is zero for the unchanged ridge and 36/25 for the trough.

![An unchanged ridge and a reversed ridge have the same normals in different positions](normals.svg)

Run `python rainfall-memory/normal_figure.py` for the [diagram](normal_figure.py). The drawing uses constructed height profiles.

For a compression test let d be the per-site change in the normal and let c be the predicted change, constant over a patch. With a bar denoting a projected mean,

    mean ‖d − c‖² = mean ‖d‖² − 2 c · mean d + ‖c‖².

Separate endpoint means give mean d, so they can rank two constant predictions on this loss. They cannot give the **absolute** loss without the paired second moment or equivalent information. When comparing partitions covering the very same sites with the same weights, the global first term still cancels. Changing the mask or the error metric can invalidate the shortcut. In particular, no such cancellation is claimed for a percentile.

An encoder comparing coarse alternatives can accumulate these summaries while it has the aligned observations. They need not be distributed with the material unless the decoder also needs them. No file-size, speed or visual gain was measured here.

Run `python rainfall-memory/check_forecast.py` and `python rainfall-memory/relief_normals.py` from the repository root. The [second check](relief_normals.py) reads only the published aggregate, verifies the table and retained failure, and tests 625 facet and 2,500 paired combinations with rational arithmetic. The facet combinations check the identities locally and need not stitch into a continuous terrain.
