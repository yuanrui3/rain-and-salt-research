# A schedule comparison can preserve every pooled loss and change the recommended visit

In this [three-destination example](MatchedLossPlan.md), two sets of forecasts have the same distribution of matched squared losses. One chooses a visit with reference expected utility +1/2. The other chooses a visit with reference expected utility −1/8, below staying home. This is a counterexample about summaries, not a measured failure of a trained planner.

## Construction

All three trips return safely. The two histories are separate decision contexts. Two schedules mean advancing the same history in a single call or split calls. Each reference is invariant to schedule. In the negative history all forecasts and reference probabilities are 1/16. In the positive history the single call is exactly correct, while the split call has one of two proposed vectors.

| Positive history, in sixteenths | A | B | C |
|---|---:|---:|---:|
| Reference and single | 12 | 2 | 7 |
| Split X | 11 | 7 | 3 |
| Split Y | 7 | 3 | 11 |

The only nonzero residual per destination lies on the positive split cell. The signed residuals are (−1,5,−4)/16 and (−5,1,4)/16. Each has mean zero and absolute values 1,4,5 in sixteenths up to ordering. The predicted probability histogram is also unchanged.

For that single residual z the three [quartet losses](Plan.md) are z²/4 for levels and z²/2 each for history and schedule. All four squared orthogonal coefficients equal z²/16. Mean absolute level error is |z|/4. Therefore even the **joint** distribution of these statistics across destinations agrees. Any fixed weighted sum agrees. Signed residuals attached to their destinations would distinguish the cases.

For a binary observation with probability q and prediction p, expected Brier loss is q(1−q)+(p−q)². Over the three positive split forecasts each has the same excess 7/128 and the same expected loss 181/768. This equality concerns expectations. A sample of binary observations need not give equal realized scores.

## Why the winner changes

With symmetric payoffs, a visit has expected utility 2p−1 and home gives zero. The best predicted trip is A in X and C in Y. Under the fixed references their utility difference is 5/8. In the negative history both choose home. If one rotates the references along with the predictions, C gets A's reference and the apparent difference vanishes. That last operation is a relabeling, unlike rotating values under fixed destination labels.

Three destinations are minimal for this particular construction with a fixed histogram, distinct references and a change of winner at equal squared loss. Exchanging two different predictions across two different references changes the sum of squared errors by 2(p₁−p₂)(q₁−q₂), which cannot vanish. With three, the displacement from X to Y is proportional to (−1,−1,2), perpendicular to the reference vector because 2 × 7 = 12 + 2. Since permuting preserves squared prediction norm, the squared error is unchanged.

Keep the action identity on each paired prediction and the reference values in the separate evaluator. Report the chosen action and its utility alongside physical and schedule errors. Do not treat either vector as evidence for a model, an archive or a real visit. The [scalar check](matched_loss.py) uses exact fractions. Run `python3 -IB scope/matched_loss.py` from the repository root.
