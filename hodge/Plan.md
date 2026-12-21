# Can a single height texture remember a stamp?

Suppose a renderer already knows what the undisturbed patch looks like. To keep the effect of a footprint across a time skip, could it store just one extra height per site, then reconstruct the **change** in the shading normal by differencing those heights? Test the representation before blaming the number of bits. If some component of the change goes around closed loops, a discrete height difference cannot carry it. A shading normal need not be a geometric normal.

For a single square, walk around it and add the four signed changes in height. They must sum to zero because the walk ends where it began. Four desired rises of one unit around that same square sum to four. Even the best choice of heights must miss by at least one unit RMS on those four edges, since the mean error already has magnitude one. Assigning every corner the same height attains that bound. This example explains the test. We do not assume it describes the stamp.

[Grid operators and stream formats](edge_code.py) · [Independent checks on invented inputs](test_edge_code.py) · Run `python -B hodge/test_edge_code.py` from the repository root.

We know the [original contact scores](../contact/README.md). This is a new diagnostic on that synthetic trace. Freeze the choices below before computing the decomposition or compression scores. No new training data, fitted weights, observations or evaluation groups.

## What goes into the code

Use [the original intervention](../contact/Plan.md), the 17 by 13 grid in increasing x then y order with y fastest, phase 100, both true masks and the analytic, table and neural materials. Recheck exact replay for one, two, four and eight subdivisions. Retain every original time (2, 3, 7, 8, 10, 12, 13, 14 and 16 seconds). The primary case is the analytic material at 12 seconds when the two branches no longer share positive film. Eight seconds is the prespecified check before drying. Other rows describe the same trajectory. Use each material’s own uncompressed branches to isolate coding loss.

Convert each upward normal to slopes (−nx/nz, −ny/nz) **before** taking stamp minus omission. Assign the x change to the outgoing east edge, the y change to the outgoing north edge. There are 208 and 204 edges respectively. Use one grid interval as the length unit. At the far x and y borders the missing components are zero by the location of the ellipse. Require this exactly. Repeat the entire comparison assigning components to incoming edges instead, so the missing components lie on the opposite borders. No wrapping, interpolation or cropping. These are two discrete conventions for the same slopes. Neither assumes the sites measure edge integrals.

## A ceiling on what a height texture can retain

Let D have one row per directed edge with −1 at its tail and +1 at its head. Let B have one column per elementary square with signs for counterclockwise traversal. The grid is connected, so D has rank 220. Successively eliminating boundary faces shows that the 192 columns of B are independent. Since DᵀB = 0 and 220 + 192 = 412, every edge vector e splits uniquely into perpendicular components g and c in the two spaces. The best unrestricted scalar texture has squared residual ‖c‖². Subtracting two height textures cannot escape the same bound. It applies only to this linear difference decoder and this slope metric.

Construct orthonormal gradient columns by differencing separable orthonormal cosine modes (DCT-II synthesis, constant omitted) on vertices and normalizing each column. Construct orthonormal circulation columns by applying B to separable sine modes (DST-I) on faces and normalizing. Sort frequencies with y fastest. Store no basis arrays. Verify both sets together against the identity and independently solve for the projection with one vertex pinned. See [Quéau, Durou and Aujol](https://arxiv.org/abs/1709.05940) for normal integration and [Jiang et al.](https://www.stat.uchicago.edu/~lekheng/meetings/mathofranking/ref/jiang-lim-yao-ye.pdf#page=22) for graph gradient projection. We apply these established ideas to a signed change between actions.

## Matched storage ceiling

Each stream has a known format and a budget of 214 bytes for one patch and time. Compare four fixed encoders. Use two contiguous blocks in each of the first three, never an adaptive choice.

| Code | First block | Second block | Bits per scalar | Bytes |
|---|---|---|---|---|
| Direct | east edges | north edges | 4 | 214 |
| Cosine | separable orthonormal DCT-II on 16 × 13 east edges | same on 17 × 12 north edges | 4 | 214 |
| Split | 220 gradient coefficients | 192 circulation coefficients | 4 | 214 |
| Height | 220 nonconstant coefficients of g in the normalized gradient basis | none | 7 | 197 |

Height represents one potential, in spectral coordinates, so high frequencies are scaled by the gradient norm. It uses the highest uniform integer width that fits. The unrestricted height bound also covers spending the remaining 17 bytes on height precision. Each block uses its own little-endian binary32 peak absolute value. Write the peak followed by unsigned codes in increasing index order, low bit first, padding the final byte of a block with zero high bits. For b bits use m = 2^(b−1)−1, round m times the coefficient divided by the stored peak to nearest integer with ties to even, clamp to [−m,m] and add m. Zero peak requires all codes m. Reserve the all-ones code as invalid. Require finite inputs and representable scales. The unstamped normal map, common decoder, clock and patch identity are shared side information. Count actual bytes. No claims about engine assets, random access, decode speed or other fields.

## Decisions and checks

Report RMS per edge for zero prediction, the unrestricted height residual, and each decoded stream. Report the fraction of input energy in c, undefined at zero energy. Also add decoded changes to the original omission slopes and reconstruct upward unit normals. Report the RMS Euclidean normal error over all 221 sites against the stamped target. This second metric has no claimed projection bound.

The primary question is whether the unrestricted height residual **exceeds** Direct’s decoded slope RMS by more than 10⁻¹². If so even perfect height storage loses to that particular short code. Otherwise withhold that conclusion. Separately, count Split as an improvement only if it beats both Direct and Cosine in slope RMS by more than 10⁻¹². Require both assignments to agree before calling either finding independent of edge convention. Report losses and ties. No pooling across times or materials.

Before using the trace, test pure gradients, pure loops, constants, a mixed field, zero, sign reversal, unit impulses and byte packing with an independent bit reader. Reject bad lengths, invalid codes, nonzero padding, inconsistent zero scales and nonfinite scales. Check Parseval, orthogonality, the projection bound and the Pythagorean split of coding error. On the trace check slopes and normal reconstruction by separate loops, identity at zero action, and agreement to 10⁻¹² absolute for unrounded checks. Withhold interpretation on failed checks. The material is synthetic. Any residual may reflect the stencil, sampling or the material itself. This is neither a test of a physical height sensor nor a perceptual threshold.
