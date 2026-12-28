# One mistaken join across nine times

[Plan](RegistrationTracePlan.md) · [Orders and scores](registration-trace.txt) · [Calculation](registration_trace.py) · [Checks](test_registration_trace.py)

The [single-time results](RegistrationRadius.md) allowed different orders at different times. We now permit just one permutation of stamped rows. Every link must preserve both depth histories at every sample and move at most one centimetre.

None of four candidate permutations reversed the normal comparison at all three times. Optimizing at three seconds reversed only that comparison. Optimizing at seven or eight seconds reversed both repeated states but missed three seconds. Maximizing the average reversed only three seconds. Each optimum was positive, so this first test **left simultaneous reversal unresolved**. The repeated state gets twice the weight of the earlier one in that average.

[The follow-up weight sweep resolved this question.](RegistrationMix.md)
