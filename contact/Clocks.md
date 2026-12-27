# When has an action stopped mattering?

A saved record can outlast a surface change. A surface change can also outlast the record. We observed both orderings in separate controlled examples. The examples use different time scales and response laws, so their durations cannot be compared.

| Question | Evidence | What remains unknown |
|---|---|---|
| Has the object separated? | In the [isolated contact pilot](PilotResults.md), 103 brief interruptions preceded sustained clearance at 1.507 s. [Sampling](SamplingResults.md) at 16 ms made the first unloaded reading premature at every starting phase. | A quiet force sample alone cannot establish separation. |
| Does the action still change the site? | In the [film replay](README.md), 56 of 221 sites still differed at 12 s. No site carried film on both branches. | An evaluation limited to jointly wet sites has no observations here. |
| Does the stored record tell us the answer? | In the film replay, forced removal at 14 s cleared all differences while the record remained until 16 s. In the pilot, the smaller queue evicted the record at tick 2700. The indentation difference still measured 209.903 µm after tick 3999. | The pilot imposes permanent deformation. Its last sample supplies no estimate of a recovery time. |
| Could the difference affect appearance? | In [eight selected pairs](AppearanceResults.md), supplying exact depths let both a network and a fitted table beat the best shared prediction for roughness and normals. | These are material outputs. Neither camera visibility nor a player's detection threshold was measured. |

## How much does a shared wet mask miss?

At 10 s, 56 sites were wet in both branches. Only 19 of those sites lay inside the stamp. Each contributed eight sixteenths of a millimetre to the difference. Summing over all 221 equally weighted sites gives 360 such units. Restricting the sum to the jointly wet sites retains 152 and excludes **26/45 of the total difference, about 58%**. This fraction compares sums on a fixed grid. It does not compare means with different denominators.

At 12 s, the full sum still measured 252 units. The jointly wet set was empty, so its mean was undefined. Run `python contact/test_clocks.py` for an independent count by horizontal strips at all nine observation times.

## A test for a return visit

Keep the original site coordinates through the skip. At each return time, compare the action and omission at every site, including sites that have dried. Report the physical difference, the material difference and the number of sites visible in both views separately. If no sites remain in view together, mark the image comparison unavailable. Record eviction, camera selection and loss of physical response each need their own timestamp. A [constructed join](../observability/ContactJoin.md) shows why even identical final levels cannot identify which physical stream belongs with a frame.

The [film replay](results.txt) is reproducible from synthetic inputs. The contact pilot used nonpublic logs. Its reported checks cover solver contact and a separate deformation state. They do not establish that a production game changes the terrain on impact.

If every solver tick is available before storage, a [summary of consecutive windows](Windows.md) preserves the load endpoints, loaded count, interruption count and sustained clearance tick. This requires a separate stream for each run, object and site.
