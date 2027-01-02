# Both reviewers can agree about the wrong pictures

At 6 seconds a pair of cameras shows obstructed glass. At 7 seconds it shows clear glass. Suppose the review software exchanges those two pairs on both reviewers' screens. Each reviewer can judge the displayed pictures correctly and agree with the other. A later spreadsheet that attaches both sets of answers to the planned pictures will reverse the observations.

This is an invented five-card example. No images were shown to people. We checked whether the recorded picture assignments could expose an error **before** evaluating the answers.

## What does the extra check catch?

The [original capture join](LabelJoin.md) checks the supplied camera identities. It cannot reconstruct a substitution if someone attaches the intended identities to the wrong judgments. The [track check](Video.md) can validate positions across each video, but both videos remain unchanged when a display exchanges two cards.

The [test](test_display_join.py) used two obstructed and three clear pairs. Every possible order of the five picture pairs was assigned to the same five card IDs for both reviewers. Both invented reviewers reported the state of the pair actually assigned to each card. The [plan](DisplayPlan.md) fixed the comparison in advance.

| Assignment | Orders | Accepted when intended keys were copied onto answers | Accepted after comparing actual display receipts |
|---|---:|---:|---:|
| Correct pictures | 1 | 1 | 1 |
| Different pictures, same five binary judgments | 11 | 11 | 0 |
| Different pictures and at least one changed judgment | 108 | 108 | 0 |

There are 5! = 120 possible orders. Swapping pictures only within the same glass state preserves the five judgments in 2! × 3! = 12 orders, including the correct one. These counts describe a deliberate stress test. They give no frequency of mistakes in a real annotation project. Some changed judgments could violate a later clearance rule. No such score or rule enters this test.

## Using the check privately

1. Before opening answers, seal the recording identity, the mapping from logger segment to replay segment, the schedule, the two assets and each planned card assignment. Keep the order of the views fixed. Track positions are zero-based presentation positions in their respective files. Each view can have its own position.
2. Keep actual display records independently of that plan. Each identifies the opaque card and two ordered asset-position pairs. Capture these from what the display used. Copying them from the plan defeats the check. Give each reviewer only the permitted views, instructions and opaque IDs. Keep forecasts and expected judgments out of the review.
3. Keep answers separate, keyed by card ID, and bind each panel privately to its source and both segment identifiers. The [first draft missed a cross-recording ambiguity](DisplayScope.md). With all local names reused, the updated check rejected either stale panel and accepted two correctly scoped ones.
4. Call [assess](display_join.py) with a trusted segment, the complete replay keys, cards, two channels and two panels. The check requires consistent tracks and compares the identities and exposure intervals derived from the selected indices against each intended replay slot. It checks both display rosters before passing answers to the original [review inventory](Review.md). A mismatch stops the batch. Keep the failed batch in the study accounting.
5. The returned private assessments preserve missing slots, short histories, unknown glass state and blade overlap. A visible image with insufficient history still needs a card. An unobserved slot receives no invented picture. Retain those distinctions before asking whether a [recovery comparison](ReviewScore.md) is possible.

**What remains undetectable?** In the deliberate failure case both display records falsely repeated the plan while the answers followed the exchanged pictures. The changed judgments passed. The checker cannot authenticate a display, determine reviewer independence, identify relabeled pixels or verify that the supplied schedule was complete in the first place.

Run `python3 -IB test_display_join.py` in this directory. The test uses manufactured metadata and synthetic judgments only.
