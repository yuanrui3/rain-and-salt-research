# A robust stage choice can hide a fragile event choice

**With an hourly step limit, refining all three events before the skip still beat both alternatives after any 42 of 164 storm pairs were removed.** A selected set of 43 omissions could put refinement of the skip itself ahead. Yet when we could refine just one event, [removing a single storm pair](EventInfluence.md) could put the initial preparation ahead of the dry spell.

The distinction matters for interpreting the experiment. The results give stronger evidence about **which stage** benefited from refinement than about **which event** deserves a smaller time step. The two repairs have different costs. We did not measure runtime. A [count of numerical steps](RepairWork.md) places every whole-event refinement above 25 times the original hourly count.

## What changed since the summary bound?

The [earlier calculation](Omissions.md) could guarantee 20 omissions from printed moments alone. It could not determine what happened at 21. Here we [replayed the same inputs](RepairSynthesisPlan.md) to recover a separate error for every pair. This gives the actual worst retained mean for each number of omissions in this sample.

We compare three paths. FC refines the earlier weather and uses coarse steps during the skip. CF does the reverse. CC uses coarse steps throughout. The common target uses fine steps and an unsplit final interval. For each pair we compute the wet-first minus dry-first thickness contrast and take its absolute error. The advantage of FC is the alternative’s error minus the FC error.

To minimize the retained mean after dropping k pairs, remove the k largest advantages. Exchanging any larger retained value for a smaller omitted one can only lower the mean. For the mean schedule row, average within each pair first so the same omissions apply to both schedules.

## How many omissions change the conclusion?

End is the smallest number of omitted pairs that leaves an advantage of at most 10⁻⁹ mm. Reverse requires a value below −10⁻⁹ mm. Never means that no nonempty subset achieved a strict reversal. Margin is the smallest retained mean advantage in µm at the earlier guarantee of 20 omissions with hourly steps or 14 with one-minute steps. Each row allows its own worst set.

| Fine / coarse | Schedule | Alternative | End | Reverse | Margin | Top five |
|---|---|---|---:|---:|---:|---:|
| 10 s / 1 h | early | CC | 52 | Never | 2.391340 | — |
| 10 s / 1 h | early | CF | 43 | 43 | 2.278273 | 38.264% |
| 10 s / 1 h | late | CC | 52 | Never | 2.374467 | — |
| 10 s / 1 h | late | CF | 43 | 43 | 2.260172 | 38.391% |
| 10 s / 1 h | mean | CC | 52 | Never | 2.382904 | — |
| 10 s / 1 h | mean | CF | 43 | 43 | 2.269223 | — |
| 2 s / 1 h | early | CC | 52 | Never | 2.392748 | — |
| 2 s / 1 h | early | CF | 43 | 43 | 2.279759 | 38.294% |
| 2 s / 1 h | late | CC | 52 | Never | 2.375900 | — |
| 2 s / 1 h | late | CF | 43 | 43 | 2.261684 | 38.421% |
| 2 s / 1 h | mean | CC | 52 | Never | 2.384324 | — |
| 2 s / 1 h | mean | CF | 43 | 43 | 2.270722 | — |
| Continuous / 1 h | early | CC | 52 | Never | 2.393097 | — |
| Continuous / 1 h | early | CF | 43 | 43 | 2.280128 | 38.302% |
| Continuous / 1 h | late | CC | 52 | Never | 2.376256 | — |
| Continuous / 1 h | late | CF | 43 | 43 | 2.262060 | 38.428% |
| Continuous / 1 h | mean | CC | 52 | Never | 2.384676 | — |
| Continuous / 1 h | mean | CF | 43 | 43 | 2.271094 | — |
| 10 s / 60 s | early | CC | 27 | 27 | 0.025080 | — |
| 10 s / 60 s | early | CF | 42 | 42 | 0.037219 | 44.652% |
| 10 s / 60 s | late | CC | 27 | 27 | 0.025080 | — |
| 10 s / 60 s | late | CF | 42 | 42 | 0.037219 | 44.652% |
| 10 s / 60 s | mean | CC | 27 | 27 | 0.025080 | — |
| 10 s / 60 s | mean | CF | 42 | 42 | 0.037219 | — |

Against CC at the hourly limit, 52 omissions could leave a tie, but no retained subset favored CC beyond the tolerance. Against CF, a strict reversal was possible sooner. With the one-minute limit the first vulnerability was instead against CC, at 27 omissions.

The last column applies only to individual schedules against CF. It gives the fraction of total positive advantage among strict wins contributed by the five largest wins. None reached half. The largest one-minute share was 44.652%, resolving a question the printed moment bounds left open.

## Checks and limits

The [calculation](repair_synthesis.py) compares all original path means and bounds with the archives. The [second calculation](test_repair_synthesis.py) uses the original replay code, converts the stored binary state values to exact fractions and removes the largest contributions from the full sum. It agrees on both decision thresholds throughout. The two calculations share a solver. Exact reduction of stored numbers cannot remove simulation error.

These are worst cases for fixed predictions on previously examined synthetic inputs. They do not measure how often storms will be missing or how a new sample would behave.
