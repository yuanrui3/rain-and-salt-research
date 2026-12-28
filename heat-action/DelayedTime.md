# A future pulse time can separate any two nearby heats

Under the [specified binary rule](DelayedTimePlan.md), every deterministic finite message computed before the pulse time is known incurs at least **176 wrong timestamps out of 541** on some input. Even an arbitrarily small open timing interval around minute 30 suffices.

For pulse time t in seconds the critical initial heat is

    h*(t) = (A/B) [exp(B (t/3600 − P/A)) − 1].

Here A = 6343/8500, B = 41652/104650 and P = 1/15. This follows by setting time to freezing equal to t/3600 − P/A hours. The derivative is positive and the threshold lies strictly inside (0,1) near t = 1800. Colder inputs retain ice and warmer inputs lose it.

At the center, the two branch limits disagree at 351 fixed timestamps starting at 2710 s. Each branch separately extends continuously to the threshold before byte rounding. All relevant rounding margins are strict. Intersecting these finitely many neighborhoods gives an open rectangle around (h*(1800),1800) where each side retains its own 351 symbols. Shrink it to keep all these observations after the pulse.

Choose more distinct heats along the threshold curve inside this rectangle than there are messages. Two share a message. Choose a single pulse time strictly between their crossing times. The decoder sees identical information for both heats, yet the two trajectories disagree at all 351 selected stamps. Their error counts sum to at least 351. This argument makes no regularity assumption on the encoder.

The [rational check](delayed_time.py) bounds both moving limits by their endpoint symbols because post-pulse age decreases monotonically with pulse time. The [results](delayed-time.txt) preserve all 351 pairs through ±0.001 s, spanning over 4.88 × 10⁻⁷ in critical heat. At ±0.01 s only 350 pairs persist. No endpoint was unresolved. This is the largest passing tested radius for the limits. It gives neither the maximal radius nor a width for the rectangle in the proof.

This worst case relies on continuous input and timing, a hidden future choice and a binary jump. A finite input alphabet can be encoded exactly. A finite timing menu permits encoding every possible output sequence in advance, and a known action permits encoding its sequence alone. The [gradual control](DelayedFraction.md) removes the jump used here. The result concerns a synthetic rule and says nothing about typical errors or engine behavior.

[A finite menu](PulseMenu.md) gives an exact message count and a quantitative interval for the two branches.
