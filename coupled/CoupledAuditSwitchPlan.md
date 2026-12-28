# Can numerical reference choices defeat the surface bound?

The [shader comparison](CoupledAuditTransfer.md) used the two-second target throughout. The [exports](../DATA.md) lack the hidden state required to restart the pane simulator at arrival. Substituting an observed scalar into the 27 streaming memories would not reproduce that experiment. Instead test a directly observable sensitivity. Adapt the [whole-night target switch](../availability/CrossReference.md) to the state comparison with uncertain surface assignment.

Use all 128 ordinary and 128 longer paired nights separately. Both sets are previously inspected. Fix every streaming and coarse prediction, and keep both orders, all 64 points and both actions on one surface per night. Compute streaming minus coarse mean absolute error of the signed idle minus parked contrast. Use scalar intensity, analytic roughness and neural roughness. For roughness score against the analytic target. The reference is either the entire two-second or ten-second replay per night. Change neither forecast when changing replay. This is a diagnostic with synthetic inputs. The two replays need not bracket the physical answer.

Report each mean under both uniform choices at the original assignment and under its most favorable and unfavorable unrestricted assignments from the four original surface and grid combinations. Also report the extrema when both target and surface can be selected per night. Do not require balanced assignments here. For each response and split fix the original two-second sign as the starting ranking. Report the fewest switches from two to ten seconds needed for a strict reversal under three rules.

1. Keep the original assignment.
2. Allow any assignment that helps the reversal.
3. Select a single subset of switched nights that reverses the sign for every assignment, including assignments chosen after seeing the switches.

Record the last non-reversing and first reversing optimal signed margins, or the best achievable margin if impossible. Zero is a tie. Record zero-based witness indices in split order. Each response can use different witnesses. Score exact sums of rounded binary64 per-night differences by common dyadic scaling. Verify via an independent dynamic program, small exhaustive examples with ties, alternate original scoring functions and agreement with prior two-second results. Report all negatives. No claim about labels at unobserved step sizes, statistical significance, new groups or the original joint decision.
