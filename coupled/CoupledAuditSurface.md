# Does the surface assignment explain the failed joint comparison?

[Plan](CoupledAuditSurfacePlan.md) · [All bounds](coupled-audit-surface.txt) · [Calculation](coupled_audit_surface.py) · [Checks](test_coupled_audit_surface.py)

No. Even if every longer night gets the surface most favorable to streaming for the action contrast, streaming still adds **0.006338119649** mean absolute error compared with coarse state under neural shading. Requiring exactly 32 nights per surface raises that lower bound to 0.006382956420. This one endpoint rules out a joint mean gain under every assignment tested by the bound.

Each night carries both weather orders, both decisions and the target to the same surface. We varied the assignment of the four fixed instance and UV grid combinations. We kept the synthetic nights and trained predictors fixed. The average over balanced assignments equals the average over the complete night by surface table because each night receives each label with probability one quarter.

Only two of the 16 mean differences can change sign under balanced assignment. Both concern idle appearance on longer nights, streaming minus coarse. Negative values favor streaming.

| Error | Original | Minimum | Maximum |
|---|---:|---:|---:|
| Roughness | 0.000153597915 | −0.000658550091 | 0.000855802006 |
| Normal angle in degrees | −0.007870578541 | −0.035508597830 | 0.012204743283 |

Each extremum optimizes one endpoint. A [separate check](CoupledAuditBalance.md) asks whether both signs can flip together. All eight neural versus procedural mean differences under finer state stay negative. The original intervals and decision remain unchanged. No new surface family was evaluated.

## Verifying the bounds

We converted each rounded binary64 loss difference to an integer at a common scale. Moving a night from one surface to another incurs the difference between its costs. A cycle of moves preserves the four totals. We applied negative cost cycles until none remained. For each minimum, including minima of negated costs, the check assigns a price to each surface and a value to each night. Their sum cannot exceed the cost of any pairing and equals it on every chosen pairing. Summing these inequalities certifies optimality. We also compared with exhaustive small examples and recomputed the crossed losses with the original scoring functions. Exactness applies to the stored numerical costs.

[Replacing the neural shader](CoupledAuditTransfer.md) tests the action comparison with analytic shading.
