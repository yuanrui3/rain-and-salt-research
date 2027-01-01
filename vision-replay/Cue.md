# What would make the previous frame useful?

In the [cause swap](Cause.md) a single disturbance flag could not say which cause persisted. We added a hypothetical second bit that indicates glass obstruction with sensitivity and specificity of 3/4. Both the current and history estimators see that bit now. Only the history correction uses it half a second earlier.

**The extra history improved probability estimates in both persistent settings. It changed zero alarms.** The benefit disappeared when both causes were independent over time. These are exact results for [three synthetic laws](CuePlan.md). No camera feature was measured.

| Stationary Brier loss | Current | Previous prediction | Glass history | Random earlier cue | Nuisance earlier cue |
|---|---:|---:|---:|---:|---:|
| A, glass persists | .0807692 | .1519231 | .0790930 | .0810235 | .0824714 |
| B, nuisance persists | .0807692 | .2942308 | .0799474 | .0810235 | .0824583 |
| C, neither persists | .0807692 | .2942308 | .0809552 | .0809552 | .0809552 |

Consider two consecutive disturbance flags. If the earlier frame also showed evidence of a drop, the earlier disturbance was more likely to involve glass and less likely to involve glare. In A that raises the chance that glass obstruction continued. In B it reduces the chance that persistent glare explains the present flag. Replacing the earlier evidence with a cue specific to the nuisance made both estimates worse. The two causes can co-occur.

At threshold 1/2, current and all three corrections miss 1/4 of obstructed samples and alarm on 1/16 of clear ones. Each has false alarm probability 1/16 at clearance and at 0.5, 1 and 1.5 seconds thereafter. Persistence alone gives 3/4, 1/16, 1/16 and 1/16 at these times. The clear event probabilities are 1331/27648 in A and 81/1024 in B and C. We condition on a last obstructed sample followed by four clear ones only for evaluation.

## Why the sign of the gain holds

Write X for obstruction, Y for either disturbance and Z for the glass cue. The current probability c is 0 when Y is zero. Otherwise it is 4/5 with a positive cue and 4/13 with a negative cue. After two consecutive flags we adjust c by a small step s = 1/16 times the difference between the preceding cue and its expected value given a flag.

    F = Y(t) Y(t−1) [Z(t−1) − 15/28].
    loss(c + sF) − loss(c) = s² b − 2s a
    a = E[F (X − c)]       b = E[F²].

The step is too small to cross the alarm threshold. For the glass cue the pairs (a, b) are (1/65, 12681/200704) in A, (9/1040, 13353/200704) in B and (0, 195/4096) in C. For either persistent law every positive step up to and including 1/4 satisfies s < 2a/b and keeps the probabilities in range. In C any nonzero adjustment of this form raises loss.

An independent calculation uses the lag covariance of the persistent cause, (1/4)(3/4)(3/4 − 1/12) = 1/8. Let f be the previous flag times its centered cue. Its mean is zero. Conditional on the persistent bit, the difference between the two means of f is 2/7 for a cue targeting that bit and −3/14 for a cue targeting the other cause. For X − c the corresponding differences are 28/65 in A and −21/65 in B. Their product times 1/8 gives a since X − c vanishes on a negative flag. For b use f² = (195/784) Y(t−1) − f/14 and the conditional mean difference 3/4 for Y. The independent control has zero mean difference for f. There is no lag covariance in C.

## What to check in real footage

The [GLARE repository](https://github.com/NicholasCG/GLARE_Dataset) offers candidate glare clips. Its [collection protocol](https://arxiv.org/pdf/2209.08716#page=3) describes 189 tracks from 33 source videos selected for signs and glare, with roughly half a second of lead-in. Those selection criteria do not establish a clear windshield. Verify the camera direction, acquisition times, clean history and glass labels separately. Group overlapping clips by original drive and storm.

In [Figure 2 of a wiper study](https://www.mdpi.com/1424-8220/21/23/8081), the blade hides a vehicle while clearing a drop. Record blade occlusion separately. If the glass is hidden, bound the change between the last independently visible obstruction and the first verified clear image. Do not assign the instant the blade exits as ground truth. Neither source establishes a paired openpilot replay. Only the source descriptions were examined.

Run `python3 -IB test_cue.py` here with Python 3.10 or newer. [Direct enumeration](cue.py) and the [moment check](test_cue.py) agree on 120 scores, 18 moments and three event probabilities. All event rates and scores print as fractions. This experiment cannot establish real-world cue quality, lane accuracy or driving benefit.
