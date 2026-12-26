# Can a record that restores shading also restart the simulation?

The [predicted coverage replay](PredictedReplayResults.md) tests reconstruction at the save time. This constructed counterexample asks whether exact shading records at that time determine the first subsequent nonzero coverage byte. Freeze before running the dynamical replay. No storm fitting, selection or held-out data.

## Why the stored inputs can agree

Start with heat and rime both zero. Compare two histories that differ only in the order of two warm hours. Use the public [cell equation](../transition/cell.py). At positive forcing a, liquid heat evolves as H ↦ λH + (1−λ)a/b with λ = exp(−b) over one hour. For the warm events below, b is common and 0 < λ < 1. If the stronger forcing comes last, the final heat exceeds that of the reversed history by

    (1−λ)² (a_strong − a_mild) / b.

Both histories stay liquid, so the two predicted coverage and frost bytes, the higher precision frost and even the auxiliary thickness byte are zero. Both shading fields therefore match at the save. The positive heat reservoirs differ.

Under common cooling with a < 0, the time to zero heat is log(1+bH/|a|)/b hours. After that the thickness grows at |a|. For any strictly positive thickness threshold below saturation, both crossing times acquire the same additive delay. Therefore the threshold crossing times differ even when the shading records agree. With arbitrary initial liquid heat over a nontrivial interval, strict monotonicity gives infinitely many crossing times. No finite record can return the exact continuous crossing time for all those inputs. This does not rule out approximate restarts or finite discrete clocks.

## Fixed construction

For every event use offshore 0, fetch 1/2, water 1 °C, sun 0, cloud 0, wind 0, rain 0, relative humidity 80% and extra frost 0. The first two events last 3,600 seconds each. Mild air is 3 °C and strong air is 8 °C. Then use −3 °C for 7,200 seconds. Score both mild then strong and strong then mild. The only observation interval is ten seconds including the save at zero. Keep both paths even if the two-hour window ends without a crossing.

Use the exact continuous solver and the ten-second solver separately. In each case report both save states and the coverage source, thickness, frost and 16-bit frost codes. Use the published packing rules, with the 16-bit frost rounded by the [replay codec](state_replay.py). Require zero save codes and identical baseline material inputs. Check both event orders at every cold observation. Report the first strictly negative heat, first nonzero source coverage byte and first strictly positive final coverage mask in seconds from save. The primary event is the source byte crossing. Distinguish it from the mask and from visible material change.

For each solver the test succeeds if both crossings are observed and at least one observation separates them. Report the count of timestamps with unequal source bytes among the 721 observations, the time difference and half its absolute value as a lower bound on the largest absolute timing error of any deterministic predictor given only the common record, clock and future. Report missing observations as censored and withhold the bound in that case. Preserve any failure. Full state is the positive control. Resetting both histories to zero heat and rime is a shared-record control. Verify identical trajectories for that control and report its timing errors.

## Checks

Verify warm forcing signs and common b, and reconstruct both trajectories independently from scalar constants. For the ten-second update use λ = (1+b/360)⁻³⁶⁰ for one warm hour. For cooling compute each step from the sign of H+a/360 and verify the actual rime recurrence, including the first frozen step. For continuous cooling solve the phase crossing and rime deposition analytically. Compare both components at every observation within 10⁻¹⁰, require identical packed codes from independent scalar packing and compare the continuous first-byte observation with a bracket on the smoothstep threshold. Stop on validation failure. Report save components and the continuous zero-heat and first-byte threshold times in seconds to nine decimal places. Give reset timing errors as reset minus full-state observation times for each event. This is an invented weather sequence with a synthetic heat budget. It does not estimate the frequency of such errors in a game or in nature.

Run `python normal-geometry/test_restart.py` for invented affine and crossing controls.
