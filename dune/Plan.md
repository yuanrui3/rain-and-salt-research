# Can a single change across the flume explain all three lines?

## Scope fixed before reading profiles

A low-cost terrain update might reuse one cross-shore change at every position across a strip of sand. Test this necessary condition on the processed start and end scans in [Conti, Splinter and Turner, Zenodo 15718380 v1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We know the [filenames](Directory.md), [calibration discrepancy and missing coverage](Registration.md). We have not opened the elevation profiles. Publish the design and invented controls before doing so.

This is a retrospective representability check on reported endpoints. Each test gets its own free change in each horizontal bin. All three lines may start at different heights. The constraint is that the change within a bin is shared by those lines. Passing does not establish a successful forecast. Failure cannot identify the cause of a difference. The distinction matters for a time skip. At a given resolution, disagreement can rule out broadcasting one change across the strip even with the entire forcing history available. Endpoint profiles alone cannot test consistency between two numerical update schedules.

## Source and eligibility

Use only the pinned profile archive and processed names in the directory audit. Stream the archive in memory. Read only the declared members in memory. Do not write them to disk or execute any file. Read two finite decimal coordinates per nonempty line, whitespace separated, with exact rational conversion. Allow scientific notation. Do not drop rows, convert zeros to missing data, deduplicate or reorder the two columns. Stop before reporting if the schema, files, numeric units across phases or a coordinate sentinel are unresolved. Include T01–T29 in the inventory. Report T26 as missing. Keep the six documented partial runs separate from the other 22. No replacements.

For each run take the intersection [a,b] of the horizontal extents of all six records. Mark an empty or zero-width intersection unusable. On [a,b], let R be the largest minus smallest initial vertical coordinate across all three lines. Mark R ≤ 0 or no initial observations unusable. Record coverage lost outside the intersection and counts per line. All quantities are relative to recorded coordinates, without relying on conversion to physical units or on the stated dune-toe position. No pooling of raw elevations across runs.

Divide [a,b] into 64 equal bins. Repeat separately at 32 and 128 bins as resolution checks. Include the left edge and exclude the right edge, except that b belongs to the last bin. A bin requires at least one recorded point in each of its six line and phase groups. Report unsupported bins. Never interpolate through an empty interval. Keep runs without usable bins visible in the inventory.

## Exact calculation

For one line in a supported bin let [i₀,i₁] and [f₀,f₁] span the observed initial and final elevations. Allow an arbitrary representative anywhere inside each range, independently. This is deliberately permissive. It makes no assumption of a single-valued surface between recorded points. The interval of possible changes is [L,U] = [f₀ − i₁, f₁ − i₀].

Allow each representative an additional absolute adjustment ε. The interval for its change expands by 2ε on either side. All three lines admit a common change precisely when the three expanded intervals intersect. The minimum adjustment per endpoint is

    ε = max(0, max L − min U) / 4.

For each run and resolution report the number of supported bins, bins requiring positive adjustment and the maximum ε/R across supported bins. Record the first maximizer and the pair of limiting line labels in ascending tie order. If the maximum is zero, report no conflicting pair. Report all runs, including zeros. A run excludes the model at the primary 1% tolerance only if its maximum strictly exceeds 0.01. Report 0.5% and 2% separately as sensitivity checks. None is a sensor accuracy claim.

The result is invariant to a common translation or positive rescaling on either axis. Check these identities and reversal of the horizontal coordinate on invented data without internal-edge hits. Edge assignment can break reflection symmetry for hits exactly on a bin boundary. Independently verify membership by direct interval comparisons, feasibility at the exact bound, infeasibility below each positive bound and the result from all ordered line pairs. Finer subdivisions can lose support. Do not assert monotonicity in resolution across different sites.

## Interpretation

The geometry check is conditional on a common coordinate convention within each run. Distinct shifts between lines or phases can mimic disagreement. The reported spans bound only the measured samples. They do not bound unobserved terrain inside a bin. A pass at any tolerance concerns a free choice of representatives and changes for these particular slices. It gives no assurance of conserved sediment volume, correct erosion physics, visual realism or a causal effect of a moisture setting. Do not count bins or scans as independent storms. No training, held-out prediction, re-ranking of materials or comparison of wave histories is planned.

## Reproduction before profile access

Run `python dune/test_strip.py` with assertions enabled for the [exact calculation](strip.py), independent bounds and coverage controls. All examples use invented coordinates. The prescribed sensitivity levels concern a fraction of relief over the shared window. They are diagnostic choices, without an assumed link to visual thresholds.

The [optional reader](profiles.py) will accept the pinned archive on standard input only with `--source`. It will read processed scans in memory, apply the [independent membership and feasibility check](check_strip.py), and print derived counts and bounds only after all records pass. The [tests](test_strip.py) use no measured elevations. Before scoring, separately validate the processed schema and common coordinate convention. If validation fails, document the reason and withhold the numerical comparison.

Line counts follow initial 1, 2, 3 then final 1, 2, 3. Each retained count is before checking the other five lines within a bin. Bin indices start at zero from the lowest horizontal coordinate. The two limiting line IDs identify the largest lower endpoint then the smallest upper endpoint. The last three indicators use strict thresholds 0.005, 0.01 and 0.02 in that order. No coverage means no score, including for the missing run.
