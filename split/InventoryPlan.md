# Can an incomplete capture log hide source overlap?

The [design check](Plan.md) sees only the examples submitted to it. Even eight intact records for every surviving example cannot certify that every planned example arrived. Before seeing outcomes, require the complete, independently retained manifest of fixed memberships, protected sources and required variants. This extension uses invented examples only. It leaves existing evaluations alone.

## Decision

Validate the entire frozen design first, with every example committed to train or test and both sides represented. Reject a conflict even if the offending example is absent on arrival. For a valid design compare arrivals by example and variant with all metadata, ignoring only row order and the order of parent IDs. Reject additions, repetitions, changed provenance, changed memberships, missing identifiers and outcome fields. Report absent examples and incomplete examples separately, with the missing variant keys. An incomplete inventory cannot pass. This check precedes site registration, coverage and scoring.

## Stress test

For illustrative *invalid* fixed designs, count the fewest lost whole examples that could make an audit of survivors alone miss every cross-set source overlap while both sides remain represented. Also compute the count without the nonempty requirement. Report counts only, never a list of records to remove. This is a sensitivity diagnostic. Never use it to repair a split or exclude observations.

Use the two separate crossings and the joining example from [the original design](Results.md), assigning the join to training. Also use a two-by-three pattern where training example one shares a parent with every test example and training example two with only the first test example. Include a complete two-by-three overlap and a valid control. Use a bipartite graph with one edge per conflicting pair, regardless of how many identities match.

Check both counts against direct subset enumeration for every graph with one to three examples per side. Test inventory decisions on every subset of a small two-method fixture and omissions of each record and each example in the eight-variant design. Test changed identities, ordering, provenance additions, duplicate and unknown records, source aliases declared via parents, unassigned records, single-sided plans and malformed fields. Compare the retained and survivor-only rules on the same incomplete metadata. No probabilities or performance estimates.
