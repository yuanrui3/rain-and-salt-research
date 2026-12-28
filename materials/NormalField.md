# Can the ice normals be used as displacement?

**The synthetic target itself gives conflicting height changes along different paths.** This matters if one tries to turn the material into terrain, infer thickness from highlights or use shading as a contact measurement. It does not invalidate the shading benchmark.

Assume a flat patch with orthonormal unit UV axes and positive normal z. A height graph would have gradient g = −(nₓ,nᵧ)/n_z. Integrating g along two paths between the same points must give the same height change. We traced closed squares of side 1/32 around 16 interior sites at four phases and four frost levels per field. At the fixed first centre (1/8, 1/8), phase 100 and frost 0.70, going right then up instead of up then right gave the following signed discrepancies in chart units.

| Field | First example | Largest absolute loop | Largest absolute curl at centres | Loops above threshold |
|---|---:|---:|---:|---:|
| Analytic target | +0.000161980914 | 0.000622969992 | 1.207710973271 | 255/256 |
| Archived network | +0.000201478742 | 0.000571293232 | 1.027663499555 | 255/256 |

### Why this can happen before fitting

Write θᵢ = kᵢ·(u,v) + φᵢ for each wave and wᵢ for its signed weight. The unmodulated vector B = Σ wᵢ sin(θᵢ) kᵢ/‖kᵢ‖ is exactly the gradient of −Σ wᵢ cos(θᵢ)/‖kᵢ‖. But the amplitude A in the [target](ice.py) depends on Σ wᵢ cos(θᵢ), **without** the frequency divisors. Different wave lengths therefore allow ∇A to point away from B. Before clipping, the curl of the implied slope is −0.14 f [(∂ᵤA) Bᵧ − (∂ᵥA) Bₓ] at constant frost f. Normalization cancels in the slope ratio. No sampled centre required clipping.

### Numerical checks and limits

The largest discrepancy between direct curl and symmetric differences was 1.974070 × 10⁻⁶ at step 10⁻⁵ and 1.9783 × 10⁻⁸ at step 10⁻⁶. Complex-step derivatives at all centres agreed within 10⁻¹². Two Gauss–Legendre orders and composite Simpson quadrature differed by at most 4.68 × 10⁻¹³ on each loop. Two loops were inconclusive under the absolute 10⁻⁸ threshold, target phase 100 at 0.15 index 7 and network phase 103 at 0.70 index 5. Indices start at zero with v varying fastest. The known gradient, unit curl, zero frost and zero mask controls passed.

These are numerical checks in a specified chart. The thresholds concern quadrature and signal magnitude, with no perceptual calibration. The result neither ranks visual quality nor tests real ice. Keep the physical height sampler independent of the shading normals.

[Plan](NormalFieldPlan.md) · [Curl and circulation by condition](normal-field.txt) · [Quadrature agreement](normal-field-loops.txt) · [Derivatives](normal_field.py) · [Independent integration](normal_field_loops.py) · [Controls](test_normal_field.py)

[How much error must any smooth height conversion incur?](NormalFieldProof.md)
