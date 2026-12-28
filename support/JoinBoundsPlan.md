# How much can a registration error change the conclusion?

Exploratory follow-up to [the swap diagnostic](JoinSensitivity.md). The single-swap results and correctly keyed counts were known before specifying these bounds. Use only the existing synthetic 8 and 10 second stamp fixture. No new fitted material or external captures.

Fix the 110 shared retained locations, the two branch contrasts, and both sets of scores. Reassign late locations to early ones by a bijection. Separate four possible restrictions, using integer lattice steps rather than a physical length.

1. Identity.
2. At most one horizontal or vertical grid step, including identity.
3. At most one such step and equal absolute thickness contrast between assigned locations (within 1e−12 mm).
4. Unrestricted on the 110 locations.

For each restriction and channel independently, report minimum and maximum number of increases and decreases using a strict threshold of 1e−12 in the reported units. Keep all three channels together under each witness permutation. Separate extrema need not share a witness. The registered assignment must be feasible throughout. These bounds are conditional on retained membership, without births, occlusions, missing values or subgrid interpolation. They describe possible count errors, not their likelihood.

Use integer assignment costs. Verify a feasible permutation and dual lower bound of identical cost for every extremum. Check small cases by exhaustive enumeration, including duplicates, equality at the tolerance, isolated sites, no feasible matching and invalid scores. Reject damaged certificates and compare with the known keyed results. Require the average within-site changes to remain fixed and the constrained bounds to nest. Report negative findings. No inference to physical motion, production contact, camera quality or real registrations.
