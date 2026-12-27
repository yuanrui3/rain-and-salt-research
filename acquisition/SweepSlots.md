# Giving each lamp every time slot helps until a sweep is lost

In the continuous-frost example, every complete four-sweep design covering all slots beat every design that repeated the same sweep and its reverse. After the worst single deletion the ranges overlapped. At full offsets the neural error with complete coverage was 0.856 millionths, compared with 1.062 to 1.129 millionths for the repeated designs. After one loss those ranges were 17.606 to 17.717 and 17.154 to 17.736 millionths respectively.

With byte frost, coverage beat repetition on both measures at full and half offsets. At quarter offsets every design tied at zero against the simultaneous **byte** target. This is consistent with the [absence of a byte crossing](Threshold.md). It does not imply zero error against continuous frost.

## Same read count, different schedules

Keep the [original physical histories](Plan.md) fixed. In each branch replay four sweeps, each assigning the four lamps to times −105, −35, 35 and 105 seconds from the target, scaled as indicated. A reverse sweep reverses the times. Use the same four assignments in every branch. The score is RMS error of the signed solver-by-weather contrast against simultaneous observation at the same precision. For the dropout test remove the same sweep in all branches, average the other three equally and keep the largest error over the four choices. A dropout in just one branch is outside this test. The [isolated loss comparison](SweepMissing.md) examines that case.

There are 24 assignments or 12 reverse pairs. Choosing two pairs without regard to order and allowing repetition gives 78 designs. There are six choices of two lamps for the outer times, with two reverse pairs per choice. Complementary outer sets yield 3 × 2 × 2 = 12 covered designs. Another 12 repeat the same reverse pair and 54 do neither.

In a covered design every lamp reads every time once. Thus with no loss, each lamp's signed estimate is exactly the mean over its four time slots, regardless of which sweeps supplied the readings. This uses only linearity of averaging after shading and holds even across byte jumps. With a missing sweep, the omitted time depends on the lamp assignment.

## All results

Rows give design count, minimum and maximum intact error, then minimum and maximum worst-deletion error. The final line per condition compares covered with repeated designs for the two metrics. Better requires every covered error to be lower by more than 10⁻¹⁰. Tied requires the entire combined range within that tolerance. Mixed denotes overlap here.

```
reference continuous 1.0
covered 12 8.546421033e-07 8.546421033e-07 1.761039994e-05 1.77463566e-05
repeat 12 1.06003892e-06 1.127847781e-06 1.715827021e-05 1.776612481e-05
other 54 9.594548505e-07 1.127847781e-06 1.716105366e-05 1.815165169e-05
better mixed
reference continuous 0.5
covered 12 2.136729891e-07 2.136729891e-07 8.793938157e-06 8.856206987e-06
repeat 12 2.650268424e-07 2.819794918e-07 8.54725261e-06 8.859643099e-06
other 54 2.398762123e-07 2.819794918e-07 8.547951038e-06 8.957376993e-06
better mixed
reference continuous 0.25
covered 12 5.341902609e-08 5.341902609e-08 4.39530525e-06 4.425000452e-06
repeat 12 6.625777996e-08 7.049596936e-08 4.267396503e-06 4.42567059e-06
other 54 5.996983416e-08 7.049596936e-08 4.267571365e-06 4.450267028e-06
better mixed
reference byte 1.0
covered 12 0.0003584610749 0.0003584610749 0.0003814954877 0.0003863737183
repeat 12 0.0004877010707 0.0005254760074 0.0004880752515 0.0005255887495
other 54 0.000417789327 0.0005254760074 0.000428994765 0.0005255887495
better better
reference byte 0.5
covered 12 3.224329548e-05 3.224329548e-05 3.855885718e-05 3.855885718e-05
repeat 12 4.327499806e-05 4.780998803e-05 4.738092676e-05 5.105087102e-05
other 54 3.676128339e-05 4.780998803e-05 4.39499487e-05 5.105087102e-05
better better
reference byte 0.25
covered 12 0 0 0 0
repeat 12 0 0 0 0
other 54 0 0 0 0
tied tied
neural continuous 1.0
covered 12 8.559316193e-07 8.559316193e-07 1.760634169e-05 1.771682492e-05
repeat 12 1.062439338e-06 1.128796263e-06 1.715425538e-05 1.773635479e-05
other 54 9.615049364e-07 1.128796263e-06 1.715481228e-05 1.812279345e-05
better mixed
neural continuous 0.5
covered 12 2.13995288e-07 2.13995288e-07 8.792250047e-06 8.841360474e-06
repeat 12 2.656267285e-07 2.822166013e-07 8.553082054e-06 8.844734834e-06
other 54 2.403887107e-07 2.822166013e-07 8.55322169e-06 8.942705794e-06
better mixed
neural continuous 0.25
covered 12 5.349959581e-08 5.349959581e-08 4.394550935e-06 4.417563893e-06
repeat 12 6.640773786e-08 7.055524606e-08 4.272175597e-06 4.418218304e-06
other 54 6.009795731e-08 7.055524606e-08 4.272210542e-06 4.442875127e-06
better mixed
neural byte 1.0
covered 12 0.0003578088899 0.0003578088899 0.0003814796833 0.0003848433736
repeat 12 0.0004887831901 0.0005226851823 0.0004891639448 0.000522805147
other 54 0.0004178851424 0.0005226851823 0.0004287881941 0.000522805147
better better
neural byte 0.5
covered 12 3.211907302e-05 3.211907302e-05 3.839557648e-05 3.839557648e-05
repeat 12 4.335908832e-05 4.739756182e-05 4.756941556e-05 5.045297242e-05
other 54 3.672494651e-05 4.739756182e-05 4.384021488e-05 5.045297242e-05
better better
neural byte 0.25
covered 12 0 0 0 0
repeat 12 0 0 0 0
other 54 0 0 0 0
tied tied
```

Run `python -B acquisition/test_sweep_slots.py` for the [planned checks](SweepSlotsPlan.md). Independent scalar evaluation and chronological gathering check every design. This is a deterministic replay of a single synthetic pair. Four repeats on an evolving physical target need not share a trajectory.
