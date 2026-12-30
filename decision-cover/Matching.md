# When departures from home reduce to a matching

The [interval example](Bands.md) allows each trip to win only one open cell. This restriction gives an exact solution for a larger family of questions. The case of discrete starts is different because a branch can hit two adjacent questions.

Assume each labelled branch of a trip hits a single cell or misses all cells. Each replacement branch may freely choose one cell or miss all. Weights within a trip are equal. Home wins everywhere initially and has priority at one half. A departure is a cell where some trip achieves a strict majority. Each lost or gained branch hit costs one, so moving between cells costs two. These are counts of indicator edits, not probability units.

For a trip with n branches, u misses and h hits in a target cell, put d = floor(n/2)+1−h. Then the least cost of making this trip win against home at that cell is

    d + max(0, d−u).

Each new hit costs one. At most u can come from misses. Every further hit must also be removed from another cell. Keeping all existing target hits and using misses first attains this bound.

Form a bipartite graph with one vertex per trip and one per cell. Use the cost above on each trip–cell edge. The minimum cost of at least k departures equals the least total cost of a matching of size k, with impossibility when no such matching exists.

* Any k departures need k distinct trips. No trip can hold a strict majority in two disjoint cells. Choose one winning trip per changed cell. Its edits cost at least the edge cost. Distinct trips use disjoint edits.
* Conversely, realize each matched edge at its minimum cost and leave the other trips untouched. Every matched cell now beats home. Which trip wins a tie between trips is immaterial.

For example, if each of two trips starts with two or three branches occupying distinct cells and no misses, the first departure costs two edits. Two departures cost four, even if the supports coincide. Choose different original cells for the two trips and move one branch within each. With a budget B the exact maximum is min(2, floor(B/2)).

## Checks

For two through five branches and two through four cells, enumerate old multisets with home winning everywhere, including misses. Check all labelled replacements for each representative old multiset. Branch permutations have the same attainable costs because the branch labels can be permuted on both sides. The formula agreed on 232 old multisets and 275,846 old and replacement pairs.

For three labelled trips with three branches and three cells, each trip has eight eligible old multisets. Combine all 512 triples. At every integer budget from zero through 18, compare matching to a dynamic program combining independently enumerated winner sets by union. A union lets several trips win against home at the same cell without counting it twice. The two methods agreed across 9,728 cases. Allowing each cell to pick its cheapest trip independently overstated the attainable number in 153 cases, by one each time.

Run `python -B decision-cover/test_matching.py` from the repository root with assertions enabled. These are exhaustive checks on small constructed sets. The proof requires single-cell hits, equal weights within each trip, no shared constraints on edits between trips and an initial home decision everywhere.
