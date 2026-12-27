# When should a missing sweep cost three more observations?

With continuous frost, discarding the corresponding sweep from the three intact branches lowered the worst error for **all 78 designs** at every tested speed and in both materials. Across individual losses it helped exactly half the time and hurt exactly half the time. A lower maximum therefore says little about a particular loss.

The result changed with byte frost. In the 12 designs covering every lamp and time combination at full offsets, common deletion made **all 192 isolated losses worse** in each material. At quarter offsets the two policies tied throughout. This example supports no universal deletion rule. A [weighted estimator](SweepRepair.md) keeps intact data while balancing the surviving times.

## Comparison

Use the [same 78 designs](SweepSlots.md) for two schedules crossed with two weather histories. Remove one of four sweeps in just one branch. Either average each branch separately over the remaining observations or discard the same sweep in all branches and average three observations per branch. Take signed differences before measuring RMS error against the simultaneous contrast at the same precision.

Using the same observation times cancels a shared additive drift in the contrast. If only one intact branch has such a drift, discarding its data can introduce error instead. Both cases appear as constructed tests independent of the simulation.

Each row reports common deletion wins, ties and losses across 16 missing positions per design, maximum error using all available data, maximum error with common deletion and number of designs with a strictly lower maximum after common deletion. The comparison tolerance is 10⁻¹⁰. Covered and repeated groups have 12 designs each and the other group has 54.

```
reference continuous 1.0
covered 96 0 96 9.873251575e-05 1.77463566e-05 12
repeat 96 0 96 9.86990466e-05 1.776612481e-05 12
other 432 0 432 9.968940554e-05 1.815165169e-05 54
reference continuous 0.5
covered 96 0 96 4.933362408e-05 8.856206987e-06 12
repeat 96 0 96 4.932638821e-05 8.859643099e-06 12
other 432 0 432 4.957399434e-05 8.957376993e-06 54
reference continuous 0.25
covered 96 0 96 2.466100533e-05 4.425000452e-06 12
repeat 96 0 96 2.465933842e-05 4.42567059e-06 12
other 432 0 432 2.4721241e-05 4.450267028e-06 54
reference byte 1.0
covered 0 0 192 0.0003753550743 0.0003863737183 0
repeat 120 0 72 0.000531859932 0.0005255887495 12
other 300 0 564 0.000531859932 0.0005255887495 54
reference byte 0.5
covered 0 48 144 3.855885718e-05 3.855885718e-05 0
repeat 12 48 132 5.105087102e-05 5.105087102e-05 0
other 294 216 354 5.105087102e-05 5.105087102e-05 0
reference byte 0.25
covered 0 192 0 0 0 0
repeat 0 192 0 0 0 0
other 0 864 0 0 0 0
neural continuous 1.0
covered 96 0 96 9.8355864e-05 1.771682492e-05 12
repeat 96 0 96 9.832570416e-05 1.773635479e-05 12
other 432 0 432 9.931494667e-05 1.812279345e-05 54
neural continuous 0.5
covered 96 0 96 4.914585646e-05 8.841360474e-06 12
repeat 96 0 96 4.91394559e-05 8.844734834e-06 12
other 432 0 432 4.93867816e-05 8.942705794e-06 54
neural continuous 0.25
covered 96 0 96 2.456726621e-05 4.417563893e-06 12
repeat 96 0 96 2.456580909e-05 4.418218304e-06 12
other 432 0 432 2.462764141e-05 4.442875127e-06 54
neural byte 1.0
covered 0 0 192 0.0003745811271 0.0003848433736 0
repeat 132 0 60 0.0005286014491 0.000522805147 12
other 306 0 558 0.0005286014491 0.000522805147 54
neural byte 0.5
covered 0 48 144 3.839557648e-05 3.839557648e-05 0
repeat 12 48 132 5.045297242e-05 5.045297242e-05 0
other 294 216 354 5.045297242e-05 5.045297242e-05 0
neural byte 0.25
covered 0 192 0 0 0 0
repeat 0 192 0 0 0 0
other 0 864 0 0 0 0
```

Run `python -B acquisition/test_sweep_missing.py` for the [planned checks](SweepMissingPlan.md). Direct removal and chronological indexing verify each error. These are dependent cases from a single synthetic history pair. No distribution of hardware failures was estimated.
