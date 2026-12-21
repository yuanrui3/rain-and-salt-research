# What can the rounded record establish?

We observe the hit height and the miss height at the same site once per second. The target is the final observed loss of a resolvable hit-minus-miss difference, with the [original three-sample rule](Witness.md). Contact, release and storage are checked separately. This calculation asks what one can infer when the heights are rounded but the clock and the baseline are known.

## One sample

All heights are integer micrometres. Write q for the spacing between stored levels. Ties round toward positive infinity. For example, with q = 4, both −2 and 1 round to zero, while 2 rounds to 4. The preimage of a stored multiple y is

    [y − floor(q/2), y + floor((q−1)/2)].

Let d be the stored hit level minus the stored miss level. The two bins are translations of one another, each with q integers. Subtracting their elements gives every integer from d−(q−1) through d+(q−1). A height difference is resolved if its magnitude is strictly greater than 10.

| Condition | What the two stored levels imply |
|---|---|
| abs(d) + q − 1 ≤ 10 | Always unresolved |
| abs(d) − (q − 1) > 10 | Always resolved |
| Otherwise | Both statuses attainable |

At seconds 0 and 1 we also know the original levels are equal. For these samples we require equal stored values and keep only the unresolved status. We do not infer the same constraint from matching later bytes.

## An exact set of outcomes

At time t let R(t) mean a resolved reading is possible and U(t) mean an unresolved one is possible. Let F be the latest time for which U(t) is false, or −1 if there is no such time. Then the possible last resolved times are precisely

    {t : R(t) and t ≥ F}.

No earlier sample can be last if a later one is forced to be resolved. Conversely, when R(t) holds and t ≥ F, choose a resolved pair at t and an unresolved pair at every later sample. Earlier choices can be arbitrary subject to their bins and the baseline. Independence of these choices is an information assumption. Imposing a dynamical law on the hidden levels could narrow the answer.

When F = −1 there is also a never-resolved possibility. With final observation E, a last resolved time t ≤ E−3 yields the bracket between t and t+1, with E−t−1 seconds of follow-up from the first quiet reading. Later last times collapse to a single censored status at E. Three consecutive samples cover two seconds. A singleton censored result can therefore coexist with uncertainty about the last resolved time.

The rounded levels themselves are a compatible integer history. So the decision obtained by taking those levels literally always belongs to the possible set. Agreement with the original history is a weaker result than uniqueness.

## Why the answer can have holes

In an invented record with q = 4, take stored differences of 20 at second 2, −12 at second 5 and zero at all other seconds through 8. The sample at 2 is forced resolved. The sample at 5 may or may not be resolved. All others are forced unresolved. The possible brackets are 2–3 and 5–6. A single interval spanning both would incorrectly include 3–4 and 4–5.

## Verification

The [interval implementation](resolution.py) constructs a witness for every outcome by intersecting the two level bins after shifting by a chosen difference. A second implementation enumerates integer pairs within each bin and all possible sequences of resolution flags. A [separate check](audit_rounded.py) advances a set of last resolved times one observation at a time and checks the archived witnesses by rounding each level again. The witnesses describe compatible records. They need not be trajectories of a particular physical model.

An [exhaustive check](test_status_sets.py) covers every sequence of forced quiet, forced resolved and ambiguous samples after the known baseline for each of the nine allowed window lengths. At q = 4 these states can be realized with a stored miss of zero and stored hits of 0, 16 and 8 respectively. We classified complete binary observation sequences using the original decision function and compared their attainable outcomes with the interval calculation on 265,707 invented status sequences.
