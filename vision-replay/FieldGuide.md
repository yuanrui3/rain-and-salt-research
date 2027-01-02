# What can I test with the observations I have?

Start with the row that describes the available evidence. An upstream row can still yield a useful diagnostic when the next one is blocked. This is a guide to the [offline protocol](Protocol.md). It does not authorize data collection.

| Available evidence | Useful question | What to retain |
|---|---|---|
| A permitted full log with an independently documented dual-camera setup | Which camera records correspond to each model output? | Counts for missing, ambiguous, invalid, late and skewed pairs. Report resets and variant changes. |
| The same bytes and two compatible readers | Do they recover the same inputs? | Compare selected fields and event order separately. Matching counts can hide changed clocks. |
| A frozen decision clock, an input recipe and independent records of selected exposures | Could these inputs have been selected in time? | Keep camera availability, pair selection and dependencies of cached inputs separate. Preserve all expected slots. |
| Synchronized observations and independent blinded glass labels as required by O1 | Does history help detect an obstruction, and does the estimate clear promptly? | Paired probability loss, misses while obstructed, false alarms after clearing, censored transitions and coverage by group. |
| Later logged lane probabilities | Can a predictor anticipate the next second of these outputs? | Report an output forecast separately. Independent spatial lane truth would be needed for lane accuracy. |

Start with the [single-log walkthrough](Inventory.md). Check [unreferenced camera records](Opportunities.md) even if every model message has a successful match. With no externally supplied schedule, keep the number of expected camera opportunities unknown.

**Try a join by hand.** In the [invented pairing example](test_pairing.py), the model message at tick 100 names narrow frame 1 and wide frame 101. Both records are at tick 61. Their successors are at tick 111. The nearest record is only 11 ticks away but is in the future. The correct pair is 39 ticks away. Keeping only records through tick 100 would make the nearest rule appear to work on that row. Test a reader against the full timeline and check that adding a suffix cannot change earlier choices. [Reader agreement](ReaderAgreement.md) and independent glass labels are separate requirements.

## A minimal review before comparing forecasts

1. **Keep a denominator.** Assign one row per planned anchor before inspecting predictions. Carry unobserved slots through the analysis. Group connected drives, storm events, repeated road sections and copies together before any split. Confirm the [complete roster](Component.md) independently of which rows the predictors return.
2. **Separate the clocks.** Capture end determines what an image can depict. Record time limits what the offline evaluator can use. A later [choice of the images](Selection.md) can impose a third limit. Keep both cameras, the source of the choice and every parent of a cached feature. Changing the withheld future must leave the earlier predictor inputs and outputs unchanged.
3. **Separate the reviewers.** Keep labels sealed from predictions. Document what each reviewer saw, including nearby frames, uncertain glass attribution, blade overlap and glare [in each view](Review.md). Preserve exposure times even if a reviewer cannot label the glass. A missing timestamp and an ambiguous label can have [different consequences](ReviewScore.md).
4. **Compare the same opportunities.** Use current evidence alone, the previous estimate, a causal smoother and a calibrated clearing baseline. Compare ordered history against the strongest baseline chosen on development data. Give the order ablation the same clock and amount of history. Keep clean and glare controls. Do not fit on the public timing fixture.
5. **Report failures alongside averages.** A lower mean loss can hide a lingering alarm after a wipe. Show misses during obstruction and alarms for the first two seconds after independently established clearance at the prescribed 0.5 threshold. A gain requires all the [protocol gates](Protocol.md), including independent groups and uncertainty. A missing gate leaves the result unresolved.

**Worked decision.** In the [synthetic review example](ReviewScore.md), clearance occurs at 6.025 s. Known clear observations at 7 and 8 s do not settle the recovery denominator. A 6 s slot could hold an exposure ending at 6.000 s or one spanning 6.036–6.040 s. The latter adds a third recovery opportunity. If the timestamp is lost, keep the other current-frame scores and withhold the recovery comparison. Never assign the missing image to the more favorable window.
