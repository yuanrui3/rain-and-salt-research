# Can the state update itself be learned?

Development experiment, 18 December 2026. Fixed before generating any new state labels. This follows the old windshield pilot's melt failures. Here the surface is an isolated native pond cell. No claim of testing windshield defrost, a complete pond, natural storms or the player intervention follows.

## Samples

Use 512 training nights and 128 development nights. Use independent NumPy generators seeded 18021 and 18022. A night includes its initial signed heat, rime, offshore fraction, fetch and two permutations of identical weather segments. Keep all variants together. No real captures. Start with a shared conditioning segment, swap wet and dry segments, append identical weather and then a common warm washout. Alternate wet-cold versus wet-warm families so the label cannot be recovered from wet-first order alone. Sample event durations in multiples of eight minutes, including long segments. Drive the portable game code directly at block boundaries. Do not interpolate from a future sample. Keep intermediate states.

Future weather and site groups are withheld. Only the exploratory data used here are included.

## Comparisons and failure modes

Use the discrete pond update at ten-second resolution as training supervision and development reference. Compare 60-second replay, a coarse step split only at each elapsed hour or weather change, a learned state correction over that coarse update and a continuous-time control derived from the same flux equations. Use the same forcing for all. The continuous limit is an important potential counterexample to the need for learning. The numerical labels are approximations to a simulator.

Fit a residual on the two state components with 96 fixed tanh random features, ridge regression and a linear skip. Pass starting heat and rime, forcing, exposure duration, offshore, fetch and coarse endpoint. Train on true starting states. Recur exclusively on each method's own estimates during evaluation. Clamp rime to [0,1] and release it when predicted heat is nonnegative. Allow signed heat to pass through zero. Report a zero-duration identity and the effect of splitting each segment into 2, 4 and 8 pieces, including subsegments shorter than training. No fitting during rollout.

Score absolute heat error (mm of ice equivalent), absolute rime error (0 to 1), absolute error in the signed effect of weather order on ice thickness, large spurious ice (>0.2 mm where the reference is liquid), and missed ice (no ice when the reference exceeds 0.2 mm). Count both signs of effects above 0.2 mm and near-ties within 0.02 mm. Report the common endpoint before washout and the final warm endpoint separately. Aggregate over night pairs. Bootstrap the learned minus coarse differences at the common endpoint over 5,000 whole-night draws using seed 18025. The development thresholds describe behavior only.

Do not open new test groups if the learned update increases common-endpoint physical errors over simple solvers or leaves new ice after a complete thaw. A method with a small one-step error can still accumulate drift beyond the available physical baselines. Report such an outcome, then prioritize a stronger question such as missing local drivers, a more complex second process, or proving when the neural detail alone has value.
