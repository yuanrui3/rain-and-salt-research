# Sensitivity of the opposed views to pointing error

We have seen [the fixed-angle results](Opposed.md). Select exactly the ten settings where independent poses overlap and the shared pair separates. This is a targeted sensitivity check. Do not estimate a success rate. Keep the same shared translations, error bounds, anchor identities and displaced hypothesis. Let camera j in the flat hypothesis additionally rotate about its own center, changing every predicted coordinate u to

    (u + 1920 j t) / (1 − j t u / 1920)

where t is the tangent of the per-camera rotation and |t| ≤ 1/1000. This is one constant error of opposite signs in the two cameras. Find the least |t| permitting overlap. Use exact rational inequalities at the target for necessity and a common pose and all readings for sufficiency. If a candidate lower bound fails any anchor, record it as unresolved and make no equality claim. Confirm feasibility independently at the bound and infeasibility 10⁻¹² below it using all features. Give an angular interpretation in arcseconds per camera, keeping the decision in rational tangent units. Include a control with zero rotation and a zero displacement. Do not infer the accuracy of a real camera or an engine.
