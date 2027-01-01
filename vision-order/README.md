# Chronology changes the probability before it changes the decision

With four equally spaced binary observations, knowing the order of the three past observations **strictly lowers expected Brier loss while leaving every decision at 1/2 unchanged** compared with the optimal forecast given their count and the current bit. This requires the symmetric model below with both error probability p and switching probability q strictly between 0 and 1/2. A fifth observation is enough to break the decision equivalence.

This is an analytical control for interpreting an offline visibility experiment. It says nothing about which history length a vehicle should use. No real sensor data, model outputs or safety outcomes enter the calculation.

## How this relates to earlier filtering results

[Ordentlich and Weissman, Corollary 3](https://web.stanford.edu/~tsachy/pdf_files/On%20the%20optimality%20of%20symbol-by-symbol%20filtering%20and%20denoising.pdf#page=9) characterize when repeating the current observation minimizes classification error even with access to the full causal history. [Lathouwers and Bechhoefer, Eq. 9](https://arxiv.org/pdf/1704.08719#page=3) give the corresponding threshold for disagreement. In our parameter range the current bit is optimal when q ≥ p(1−p). For p = 1/4 this starts at q = 3/16.

The log-odds recursion follows the two-state Bayesian update of [Glaze, Kable and Gold](https://doi.org/10.7554/eLife.08825). The loss comparison is an instance of [forecast refinement under proper scores](https://arxiv.org/pdf/0806.0813#page=7).

Our comparison retains the current observation **and a count** from a fixed window. For example, at q = 1/8 and p = 1/4 the history 0001 votes negative under both four-bit methods, while the current bit votes positive. The question here is how much retaining order adds once the count is known. We use this calculation as an evaluation control and make no claim of priority.

## The comparison

The hidden state starts at equal odds and switches with probability q per half-second. Each independent observation reports the wrong state with probability p. All three forecasts know the law. The current-only forecast conditions on the last bit. The count forecast adds the number of preceding ones. The ordered forecast adds which past bits were one. For binary data, the count retains the whole unordered past. Reversing the past still conveys order, so the [plan](Plan.md) includes that as a separate stress control.

Threshold ties count as positive. The grid includes boundary controls at q = 0 and q = 1/2, and an alternating stress case at q = 3/4 outside the proof. At p = q = 1/4 these words have the same current observation and the same count. Each word runs from oldest to newest.

| Observations | Ordered posterior | Count posterior | Current only |
|---|---:|---:|---:|
| 0011 | 11/14 | 225/322 | 3/4 |
| 0101 | 63/94 | 225/322 | 3/4 |
| 1001 | 21/34 | 225/322 | 3/4 |

Pooling uses the probabilities of the histories. Their relative frequencies are 2016, 1504 and 1632. Averaging the three fractions with equal weights would change the comparator.

Over all histories the expected Brier losses are 0.187500 for current, 0.179869 for count and 0.176989 for order. Using the ordered forecast on reversed past observations gives 0.187918. Comparing only with that reversal would substantially overstate the gain from retaining order. Miss and post-clear false-positive rates all equal 1/4 in this setting.

The [six settings](OrderTable.md) yielded four strict probability gains over count, with no changes to any threshold vote. At q = 1/2, the current state is independent of all previous ones. At q = 0, order is redundant and a clearance event has zero probability. At q = 1/16 and 1/8 both historical forecasts can still trail current alone on late recovery, with false-positive rates of 13/32 versus 1/4. The joint criterion compares order to count only. Stationary Brier loss and conditional recovery probes use distinct denominators.

## Why all four-bit votes agree

This argument followed the grid and an [exploratory polynomial check](VotePlan.md). It applies for 0 < p < 1/2 and 0 < q < 1/2, with a balanced prior and equal time steps. Let a = log((1−p)/p). Starting from z = 0, the filtered log odds update as

    z ← f(z) + a for a one, or f(z) − a for a zero,
    f(z) = log(((1−q) exp(z) + q) / (q exp(z) + 1−q)).

The function is odd and strictly increasing. Its derivative is (1−2q) divided by 1 + 2q(1−q)(cosh z − 1), so it contracts distances by at most 1−2q.

Fix the current bit at one. Moving a past one later by replacing adjacent 10 with 01 increases the log odds after the pair. Indeed its gain is 2a minus the difference between f at two arguments separated by 2a. This is strictly positive and later updates preserve the ordering. Changing any zero to one also increases the answer. Thus among words with at least one past one the smallest final log odds occur at **1001**.

Set b = a − f(a) > 0. The final log odds for 1001 are a − f(a + f(b)). Since f(a + f(b)) < f(a) + f(b) < f(a) + b = a, even this least favorable word votes positive. Every mixture within one of these count groups must vote the same way. A past of three zeros determines a unique word, including any possible threshold tie. Complement symmetry covers the other current bit.

To see the strict probability benefit, write O for the full posterior, K for the count posterior, and Y for the current state. Conditional expectation gives

    E[(Y−K)²] − E[(Y−O)²] = E[(O−K)²].

Every history has positive probability. The adjacent swap changes O strictly inside a common count group, so the right-hand side is positive. This explains how probability quality can improve while all votes, even on separately selected recovery histories, remain identical. The same squared-distance identity holds for the reversed rule in place of K because it is a function of the full observations. Reversal is invertible and does not discard information.

## Where the conclusion breaks

The [length follow-up](LengthPlan.md) adds one older observation. At p = 1/4 fix the current bit at one and exactly one of four past bits at one.

| q | Count | 00011 | 00101 | 01001 | 10001 |
|---:|---:|---:|---:|---:|---:|
| 1/16 | 89/198 | 1697/2958 | 1053/2342 | 2571/6634 | 2529/7166 |
| 1/8 | 93/166 | 1401/2006 | 807/1442 | 645/1334 | 681/1526 |
| 1/4 | 51/76 | 25/32 | 45/68 | 39/64 | 45/76 |

At q = 1/8 the count forecast is above 1/2. The last two ordered forecasts fall below 1/2. This establishes a possible threshold effect. It does not establish a recovery gain, a minimum practical window, or novelty relative to prior filtering theory. The fifth observation lies two seconds before the present, outside the four-input control.

## Does the gap disappear with longer windows?

At p = 1/4 and q = 1/8, **every window of length at least five has a classification error gap of at least 31/8192** between the best decision from the current bit and past count and the full ordered decision. This is an absolute difference of about 0.38 percentage points under the stationary model. The [exploratory extension](SuffixPlan.md) uses a fixed pair of suffixes to avoid extrapolating a finite scan.

For n ≥ 6 fix any observed prefix of length n−6. Let u be the posterior probability of hidden state one just before the last six observations, with u = 1/2 for the empty prefix. For suffix s write Δ(s) for the conditional probability of observing s and ending in state one minus the conditional probability of observing s and ending in state zero, given the prefix. This includes the probability of s itself.

Begin with state masses (1−u,u). Before each suffix observation multiply the row vector by the transition matrix with diagonal 7/8 and off-diagonal 1/8, then multiply its two entries by (3/4,1/4) for a zero or (1/4,3/4) for a one. Subtract the final zero mass from the one mass. This gives

    262144 Δ(010001) = −871 + 750u
    262144 Δ(000011) = 2969 − 2130u.

The words have the same count and current bit, yet require opposite decisions for every u in [0,1]. The second margin is always larger in magnitude. A rule using only count and current must give both the same decision, losing at least (871−750u)/262144 in conditional error relative to the ordered rule. Complement both suffixes, keeping the same observed prefix. Symmetry exchanges u and 1−u and reverses both signs. The pairs are disjoint. Adding their bounds gives 992/262144 = 31/8192 for every prefix. Averaging over prefixes preserves the bound. Other words cannot cancel it because the full posterior minimizes error separately at each word.

For n = 5 the balanced-start margins for 10001 and 00011 are −41/16384 and 199/16384. Adding the complementary pair gives a bound of 41/8192. Enumerating all words yields an actual gap of 13/2048 at length five. For one or two bits the count and current preserve the full word. For three, the only nontrivial group ending in one contains 101 and 011. The former ends at a−f(b)>0 and the latter has larger log odds by the swap argument. Complement symmetry finishes the case. Thus five is the first length with a decision gap at these parameters.

The [independent check](suffix.py) enumerates hidden paths for each suffix, checks affine interpolation and sums the full risks at lengths five through eight. The uniform bound uses the prefix argument. It does not require that longer histories have monotonically larger gaps.

## Reproduction

Run `python3 -IB verify_order.py`, `python3 -IB vote.py`, `python3 -IB length_check.py` and `python3 -IB suffix.py` here. The [report check](verify_order.py) recomputes all grid rows and verifies the example fractions. [Exact enumeration](order.py) checks the posterior recursively and the loss decomposition algebraically. The [grid audit](vote.py) found the same switch interval (0.1786, 0.1787) for the singleton word 0001 in both predictors at p = 1/4. The proof above covers the bracket and ties without interpolation. The [independent length check](length_check.py) compares integer forward sums with explicit latent paths. The general proof and longer example are exploratory extensions.
