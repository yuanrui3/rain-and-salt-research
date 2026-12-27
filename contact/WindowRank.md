# What a saved contact can tell us after a skip

A simulator sees a stream of loaded (L), clear (C) and measured intermediate (U) ticks. Suppose we keep the [five event statistics](Windows.md) and want to combine adjacent windows later. **For 4,000 ticks, 52 bits suffice and 51 cannot always work.** A different question, whether the surface carried load at an arbitrary earlier tick, can require hundreds more bits even when the summary is already known.

All bit minima here are for fixed-width records within the specified class. The clock origin and length are external. Every tick must be valid. This counts all strings of these flags, without imposing a particular contact solver. There is no encoding of pressure, indentation, storage traffic or missing feedback here.

## Which windows can share a code?

Use the first and last loaded ticks, total loaded ticks, number of loaded runs and start of the final uninterrupted clear suffix. The suffix starts at the window end if the last tick is not clear. These fields suffice by the [merge rules](Windows.md). A run count of r gives r−1 interruptions when there is load.

To see necessity, allow arbitrary adjacent context, an unrestricted clearance cutoff and a minimum suffix length of one tick. With at least one load, querying from the start of this window alone exposes every field. If the suffix is empty, release is unavailable, which identifies that value too. With no load the suffix is invisible to that query. Prepend a single L, keep the cutoff at the original start and query again. Now every different suffix gives a different answer. Thus merging requires a distinction that a stand-alone report can discard.

For length n the number of possible summaries is

    n + 1 + Σ[d=1..n] (n−d+1)(n−d+2)/2 × (1 + floor((d−1)²/4)).

The first term counts windows with no load. Otherwise let d be the inclusive length from first to last load. Split the remaining n−d ticks among the leading part, trailing non-suffix part and final clear suffix. Any nonempty trailing non-suffix part must end in U, so all these splits are possible. Between the first and last loads a single run fills the span. For r ≥ 2 the number m of loaded ticks ranges from r through d−r+1. Summing these choices gives the final factor.

| Ticks | Summaries | Minimum bits |
| ---: | ---: | ---: |
| 1 | 3 | 2 |
| 9 | 471 | 9 |
| 16 | 5,789 | 13 |
| 33 | 181,203 | 18 |
| 50 | 1,386,631 | 21 |
| 1,000 | 4,177,229,626,351 | 42 |
| 4,000 | 4,269,342,674,005,401 | 52 |

The [encoder](window_rank.py) orders loaded cases by span, leading length, suffix start, run count and loaded count, after the no-load cases. Within each parity of d the summand is quartic. Finite differences give its prefix sum from five values, so decoding uses binary searches without a table of all lengths. A whole-byte record for 4,000 ticks occupies seven bytes. These costs exclude clock metadata and any index.

## What the summary forgets

The [published hit statistics](WindowResults.md) specify first load 554, last load 1499, 843 loaded ticks and 103 interruptions. Clearance began at 1507, later than the cutoff of 1500. That identifies the final clear suffix. The record ranks 382,016,734,688,739 from zero. The following counts condition on those statistics alone. They deliberately ignore all additional sample timings and physical constraints.

For r ≥ 2, the number of binary load patterns is

    choose(m−1, r−1) × choose(d−m−1, r−2).

Cut the m loaded ticks into r positive runs and the remaining d−m ticks into r−1 positive gaps. A window with zero or one run has a unique binary pattern. Here d = 946 and every gap lasts exactly one tick. There are choose(842, 103) possible patterns. **An exact answer to any single tick chosen after saving needs 447 additional bits in this class.** Any two different patterns disagree at some such tick.

To recover all three flags, every unloaded tick before the suffix can be C or U except the tick immediately before the suffix, which must be U if unloaded. Here 554 leading ticks, 103 internal gaps and six trailing ticks give 663 extra binary choices. In total the exact detail needs 1,110 bits given this summary. The [detail encoder](window_detail.py) ranks both compositions by their internal cuts and appends the remaining flag choices. For a composition with cumulative cut positions c₁ through cₖ, its zero-based rank is the sum of choose(cⱼ−1, j). To invert, take the largest possible final cut whose term fits the remaining rank and work backwards. Store the loaded composition rank as the high digit and the gap composition rank as the low digit, using the number of possible gap compositions as radix. This attains both bounds. These are conditional costs for one class. They are not worst-case savings for arbitrary input.

[Summary tests](test_window_rank.py) enumerate every string through length nine, check a separate count by runs and round-trip summary ranks up to length 2³². [Detail tests](test_window_detail.py) exhaust the inverse images through length eight and check constructed longer strings. The public checks use aggregate numbers and invented strings. They do not reconstruct the private pilot log.

## If the replay must guess the missing ticks

On the 944 interior ticks, the summary permits any 103 nonadjacent single-tick gaps. Compare a proposed binary load mask with the true one by counting disagreements. Assume no other knowledge. The following worst-case bounds apply to this information model only.

* An unrestricted deterministic mask can guarantee **103 errors** by predicting load throughout the interior. Two valid masks with disjoint gaps differ on 206 ticks. By the triangle inequality no answer can guarantee fewer than 103.
* A deterministic mask that must itself match the summary can suffer **206 errors** whatever it predicts. After removing its 103 chosen gaps, at least 841 positions remain. At least half belong to one parity, so an adversary can pick 103 other nonadjacent gaps. This argument needs enough space. With just four interior positions and two gaps, choosing the two ends forces an overlap, limiting errors to two.
* If the true mask is fixed before a random draw, the minimum worst-case **expected** error of a summary-consistent mask is **183.523** ticks, rounded. Arrange 103 gaps two ticks apart and draw a uniform cyclic shift over the 944 positions. The gap set stays nonadjacent even at the wrap. Every position has probability 103/944 of being a gap, so the expected number of disagreements against any fixed compatible mask is 2 × 103 × (1 − 103/944). Drawing the true mask from the same distribution gives that same expectation against every compatible guess, proving the lower bound by averaging.

The [checks](test_window_risk.py) include the four-position counterexample and all 944 shifts. This construction demonstrates why plausible motion between checkpoints can disagree with the actual history even if every stored event statistic matches. It is not a model of how contacts physically recur.
