# Can the proposed transfer test be split at all?

The [protocol](../PROTOCOL.md) asks for new storm families, new initial surface instances and new camera paths on the same test. A balanced list of capture pairs does not by itself guarantee that such a split is possible. Check the proposed design before rendering, fitting or viewing outcomes.

This is a prospective metadata check with invented records only. It will not assign, resplit or evaluate any study cases. In particular the [existing scalar forecast folds](../availability/Transfer.md) test a different claim.

## Inputs and decisions

Declare a list of complete matched examples. Each example groups all required variants of the same pair, with one source storm family, one initial surface and one path family. For the demonstration, cross histories A and B with early and late schedules and two methods. The eight records count as **one** example. Require the full declared set exactly once. A real study must specify its own variants, including reference conditions. Retain extra grouping IDs for shared parent observations or derived variants. Distinguish identical strings belonging to different factor types.

Hold all records with a common protected ID on the same side, including records linked through other examples. A component may have a training or test assignment fixed by earlier use. Conflicting commitments invalidate the entire proposed split. Report component sizes, compulsory train and test counts, feasibility of each possible test count and the exact counts reachable without dropping records. Require train and test both nonempty. Do not choose an assignment or optimize against outcomes.

Reject empty designs, unknown fields, blank identifiers, duplicate records, inconsistent provenance, incomplete variant sets and conflicting assignments. A label or score in place of metadata must fail closed. The checker trusts declared identities. It cannot discover two aliases for the same source or a dependency omitted from all records.

## Verification

Compare the component calculation to direct enumeration of binary assignments for every nonempty subset of a two by two by two source grid. Include a chain linking otherwise disjoint endpoints through successive storm, surface and path matches. Check propagation of fixed memberships, extra provenance links, collisions across factor types, input order and renaming. Check nonempty constraints and a disconnected design where the requested size is impossible.

For an illustrative four by four by four design, examine both a complete crossing and a design with two identities of each factor reserved for each side before crossing within sides. Add one capture linking the blocks. Compare feasible counts with a separate count by factor memberships. Do not assume that connected components provide independent statistical replicates. This check only answers whether the exact grouping conditions can be met with the planned examples.
