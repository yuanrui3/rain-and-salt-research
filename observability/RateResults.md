# Limiting how fast the ice material changes still permits a ranking reversal

**One missing reference trace was enough to permit a strict reversal in all four comparisons.** With the complete reference, the lookup table had lower mean squared interaction error than the neural material. We constructed alternative reference values for one site that favour the network, even when the site's shading normal can turn by at most about 18.15° over the full frost range. This is a stress test of incomplete reference evidence. We did not lose any measurements, observe a reversal in the original data or change either model.

A trace covers four endpoints on each of 128 training nights for one phase and site. Losing it hides 512 material outputs. Both methods retain the same predictions. We assume the reference inputs, coordinates and all other traces remain available. We allow the most consequential site to be selected separately for each endpoint of each comparison.

## Results

Entries are neural minus table mean squared error in the signed weather-by-action interaction, **multiplied by one million**. A positive value favours the table. All calculations use the same 32,768 night and site combinations. The ten-second replay checks numerical sensitivity on the same nights.

| Step | Channel | Complete | Bound with one trace missing | Feasible values found |
|---|---|---:|---:|---:|
| 2 s | Normal | +0.3671 | −10.9833 to +9.2422 | −10.6116 and +9.0085 |
| 2 s | Roughness | +1.7271 | −7.1918 to +6.7087 | Both limits |
| 10 s | Normal | +0.3684 | −10.9879 to +9.3724 | −10.6179 and +9.1375 |
| 10 s | Roughness | +1.7491 | −7.2620 to +6.8263 | Both limits |

For the two-second normal comparison, [requiring equal reference outputs at identical frost inputs](TraceResults.md) left an interval 250.7416 millionths wide. With the new rate and anchor constraints, the enclosing interval is 20.2255 millionths wide. The earlier width is 12.4 times the new upper bound on width. The feasible negative result of −10.6116 millionths comes from directly rescoring unit vectors. The enclosing interval alone could not establish this reversal.

The complete data favour the table in each case, so the minimum budget for a possible loss of that preference is exactly one trace. Both the lower bound on the budget and the constructed upper bound are one for normals. The scalar budget is also one. At that budget we found four strict reversals, zero cases certified unchanged, zero tie-only outcomes and zero unresolved cases. The [full report](rates.txt) separates outer crossings from feasible ones. No claim is made about a single common site reversing all four comparisons.

## What the constraint buys

The [published plan](RatePlan.md) fixes how fast the synthetic material can change with frost, independently of the passage of time. At zero frost the normal points straight up and roughness is 0.09. At each site we group equal frost inputs and order the distinct values. The derivative limit sets a travel budget between neighbouring values. All claims are conditional on those assumptions.

For roughness the limiting increments are attainable in the specified class. For normals the outer calculation first permits vectors to change length. We separately move a unit vector on great circles to produce feasible paths. They are witnesses, with no claim that they attain the exact normal extrema. An [invented vertical example](RateExample.md) shows how the relaxation can cross zero without proving a reversal. A [separate tangent-plane argument](Tangent.md) resolves that example and was kept outside this comparison.

The admissible functions obey bounds derived from the reference equation but do not have to match the equation itself. They may turn abruptly as a function of frost, vary independently between sites and differ between the normal and roughness analyses. These freedoms can exaggerate uncertainty compared with an actual ice surface. This exercise uses synthetic training cases and a deliberately adverse loss of evidence. It gives no probability of a reversal in a game or in measured ice.

## Checks

The [comparison](rate_comparison.py) first reproduced the earlier complete and repeated-input results. It checks reference travel, shared inputs, channel limits, nesting, all budget curves and direct losses at the proposed endpoints. The [independent calculation](audit_rates.py) works in the original order of nights, builds coefficients by phase, uses prefix sums and midpoint integration, and solves the budget problem by a separate recurrence on raw errors. This check reproduces the outer limits and their first crossings. It does not choose the spherical paths.

Run `python observability/test_rate_comparison.py`, `python observability/rate_comparison.py`, `python observability/audit_rates.py` and `python observability/check_rate_report.py`. The [report checker](check_rate_report.py) tests the decisions against earlier losses and rejects four deliberately corrupted versions. The predeclared absolute comparison tolerance is 10⁻¹² before scaling.
