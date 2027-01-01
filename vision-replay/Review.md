# A missing assessment is not a clean control

An evaluator can see glare through unobstructed glass or through a drop. A wiper can also hide the region where a drop would be visible. The [two-reviewer check](review_pair.py) keeps these observations separate. Its inputs are a trusted roster, an independent recording identifier and two complete sets of blinded assessments keyed by both camera receipts. No prediction goes into the check.

Each reviewer supplies three pairs of judgments in main, wide order. Record 1 for presence, 0 for confirmed absence or an explicit unknown for the glass obstruction, glare and blade overlap in the region of interest. The caller must define the region, full exposure and rubric in advance. Use an unknown when one of those cannot be verified. Require agreement on glass across reviewers and cameras, with blade overlap ruled out everywhere. Report glare per camera. An unknown glare judgment can leave an agreed glass label usable while ruling out a clean or glare control.

The [manufactured test](test_review_pair.py) passed all 81 assignments for each of the three fields with the other fields set to zero. In a five-image example it retains one clear control, one glare control and one case with both glare and obstruction. The other two pairs are unresolved. One carries both a blade-overlap flag and a disagreement on glass. Discarding the disagreement would obscure why it needs review.

The [plan](ReviewPlan.md) also requires rejecting incomplete panels, substitutions and duplicates. Reordering complete panels leaves the results unchanged. A missing image remains unavailable. A short-history slot keeps its recorded status even if both reviewers know the glass state. Consumers must check the original status separately before scoring. Agreement cannot establish reviewer independence, hidden glass state or an exact clearance instant. These artificial combinations give no frequencies for real drives.

A [follow-up review](ReviewScorePlan.md) found an incomplete explanation. If one reviewer saw a drop on the main camera only and the other verified clear glass on the wide camera only, the pair was already unresolved. The initial flags recorded unknowns but missed the cross-view conflict. The revised check retains both explanations and preserves the original glass label rule.

Run `python3 -IB test_review_pair.py` in this directory. See the [receipt join](LabelJoin.md) and the [candidate nuisance controls](Cue.md).
