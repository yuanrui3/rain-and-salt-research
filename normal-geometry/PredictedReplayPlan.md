# Can material input replay dispense with reference coverage?

The [replay study](StateReplayResults.md) supplied a coverage byte from the reference ice simulation. The [predicted coverage study](../coverage/Results.md) evaluated the material before serializing its inputs. This retrospective comparison combines the two tests on previously inspected synthetic data. Freeze before evaluating serialized predicted-coverage records on storm fields.

## Change one input source

Repeat the [input replay protocol](StateReplayPlan.md) with the original 164 storm pairs, both weights and numerical paths, all 16 sites and both frost precisions. Retain the original folds, masks implicit in the material, network and event ordering. No tuning. The sole change is the source of j. For each arm and schedule separately use its own predicted thickness to compute the coverage byte with the original [packing function](../shelter/check.py). Never share this predicted byte between schedules by assignment. Retain the original frost input in each branch, including the original byte rounding for byte targets. Check both against the earlier reconstruction and verify the arrays are unchanged.

Compare each replay to its own uncompressed predicted-coverage target, including for continuous frost. Keep G8, J8 and J16. Repeat the same per-arm and signed gap tables, metrics, numerical checks and thresholds, including the sensitivity omitting pair 30 only at scoring. Report disagreements between paths. Verify all byte-frost J8 and J16 material components to 10⁻¹². Verify RMS values independently using decimal input rounding, a second material evaluator and a three-lamp ring. Stop on validation failure.

## Decision

The primary test is G8 on all pairs with byte frost. Require a strict increase at the higher weight for the original and replayed diffuse and roughness scores, plus RMS replay error below original RMS drift by more than 10⁻¹² in both arms and channels. Use the first numerical path, preserve all misses and report both paths. For a matched comparison print the change in G8 error from the earlier reference-coverage report for each primary arm and channel in millionths, rounded to six decimals after subtracting the two displayed table values. This descriptive difference compares two different targets. It does not measure prediction error against actual ice.

## Code validity

For each path and arm, inspect all 656 byte-frost J8 records. Independently compare the packed source and frost bytes to rational evaluation of the [joint interface](JointBytes.md) treating each binary64 thickness and rime as exact. Count mismatches separately from codes outside the allowed set. Check admissibility both by rank and by direct comparison to the maximum frost at that coverage. Report distinct pairs, invalid count, mismatches and first failing index in row-major order for each failure type. Keep all observations for replay even when the joint packer rejects a pair. Verify round trips of all admissible codes. As a negative control run the same admissibility check using the previously supplied reference source byte and unchanged predicted frost. Do not require reference records to be valid under a shared thickness. The rank check concerns numerical consistency of bytes. It cannot establish that particular histories are physically realizable.

Report the number of storm and order combinations with unequal predicted coverage bytes across schedules out of 328 per arm and path. Do not drop equal bytes. The study estimates neither storage overhead nor engine performance. The 16 sites still share one frost and coverage value per cell.

Run `python normal-geometry/test_predicted_replay.py` for invented records.
