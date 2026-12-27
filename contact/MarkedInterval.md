# Updating the interval where the action still matters

A decoded record consists of an ordinary baseline F and a half-open interval [t,u) of initial depths where the marked addition raises the final depth by one. Write L(F,k) for the first input whose output reaches k. Return N+1 if none does. For a ramp with floor c, width w and first rising edge at a, the answer is zero if k≤c, N+1 if k>c+w, and a+k−c otherwise.

* Put ordinary weather P before the marker's chunk. Its output must lie in [t,u). The new interval is [L(P,t), L(P,u)).
* Put ordinary weather S afterward. Suppose S rises on the edges starting at b through b+h−1. Intersect [t,u) with [L(F,b), L(F,b+h)). Only on those inputs does the extra unit survive S.

Represent every empty result by [N+1,N+1). Compose the baselines as in the [probing method](MarkedMerge.md). The update uses a fixed number of integer operations on already decoded fields. It makes no calls to the paired endpoint evaluator. This excludes unpacking the rank and says nothing about wall time.

We compared every marked and ordinary combination in both orders through cap 8. Then we placed 20 sampled ordinary ramps around a marked record. At cap 255 the two branches became identical for every input in 509 of 512 cases. At cap 16 one pair started identical and 506 more became identical. At cap 65,535 the count went from zero to 509. No erased effect returned. Each step agreed with the probing method and the final sampled endpoints agreed with direct replay.

Equality of the two functions survives composition on either side. Equality at just one input is weaker. Earlier weather can move that input into the affected interval. These sampled ramps were chosen for testing and give no estimate of the lifetime of a real mark.

[Plan](MarkedIntervalPlan.md) · [Interval update](marked_interval.py) · [Replay checks](test_marked_interval.py) · [Counts](marked-interval.txt). History rows give cap, sample size, initially equal, finally equal, newly equal and returns.
