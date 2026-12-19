# One missed visit can leave two different loss intervals

On the invented schedule below, a mark resolves at ticks 0 and 1 and lies below resolution at tick 4. One obscured observation at tick 5 leaves two possibilities. The mark might have stayed quiet, or the survey might have missed a rebound. Both possibilities agree with every observed value.

[Rules](Gaps.md) · [Algorithm](gaps.py) · [Independent enumeration](test_gaps.py) · [Report](gaps.txt)

## A sampled result, with gaps preserved

R means resolved, Q means at or below resolution, and ? allows either. Each row uses the same planned visits. A bracket (a, b] indicates the last resolved tick a followed by the first tick b of the terminal quiet run. No interpolation or continuous monitoring is assumed.

| Case | 0 | 1 | 4 | 5 | 8 | 9 | 12 | Compatible decisions |
|---|---|---|---|---|---|---|---|---|
| Complete | R | R | Q | Q | Q | Q | Q | (1, 4] |
| Middle visit obscured | R | R | Q | ? | Q | Q | Q | (1, 4] or (5, 8] |
| Final visit missing | R | R | Q | Q | Q | Q | ? | (1, 4] or insufficient follow-up |
| Observed rebound | R | R | Q | R | Q | Q | Q | (5, 8] |
| Earlier gap | R | ? | ? | R | Q | Q | Q | (5, 8] |

Replacing the middle gap with zero forces the first answer. Collapsing the two intervals to (1, 8] would include (4, 5], which cannot be the final bracket under this observation rule. Earlier missing visits cannot change the last resolved tick once a later resolved observation is known.

## Why the reverse scan works

For a proposed last resolved tick, the tick itself must allow R and all later ticks must allow Q. These conditions suffice when the unknown states can be chosen independently. Scan backward, adding the decision for each candidate until a mandatory R makes every earlier candidate impossible. If no mandatory R occurs, include the never-resolved possibility. This costs one scan plus the returned set, regardless of the number of missing visits.

A **unique bracket** exists exactly when the last symbol other than Q is R and at least three Q visits follow it. The integer clock ensures those three visits span at least two ticks. If the last non-Q is unknown, making it R and making it Q cannot both give the same bracket. A unique censored result only means that no completion supplies the required follow-up after the last resolved sample.

## What was checked

We compared the scan against 174,760 complete histories across 19,680 combinations of clock and observation string. This counts completions separately for each input. All 49,208 ways of choosing one unknown slot passed a second check. Splitting that slot into the R and Q cases and taking their union recovered the original set. On the 510 complete unit-clock strings the original [contact function](witness.py) agreed exactly. Independent integer enumeration checked 784 pairs of level intervals, including threshold ties. Fourteen invalid inputs were rejected.

Run `python -B contact/test_gaps.py` from the repository root. The tests use invented records only. No missing slot certifies loss. A bracket requires a declared schedule, a common measured quantity and a resolution justified separately. The original [contact eligibility check](Evidence.md) still requires synchronized records. Shared calibration errors can make some independent completions impossible.
