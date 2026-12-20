# How well do the decoded maps preserve the response to defrost?

**The primary reversal criterion failed.** Compared with sixteen independently encoded maps, three basis maps anchored at clear glass had larger normal errors at individual endpoints but smaller errors in the effect of weather order on defrost when averaged across tiles. Both statements held together on five of eight tiles. The [published rule](https://github.com/yuanrui3/rain-and-salt-research/blob/3b1fdcc7448852e7de4f55e50783e12b116896be/texture/InteractionPlan.md) required seven as well as the pooled result.

## What was compared

The [earlier block experiment](Results.md) found that a compact material captured differences between adjacent frost levels well. The four levels encountered when comparing actions can be far apart. We asked whether the compact material still gets the effect of changing the action right. The [follow-up protocol](InteractionPlan.md) fixes the decision rule.

Each of 512 synthetic training nights has rain-first and cold-first histories. Within each history we compare 180 seconds parked with 180 seconds idling with automatic defrost. We subtract the cold-first response from the rain-first response. This interaction depends on four endpoints. The experiment holds the simulated frost values fixed across material encodings. Idling and automatic defrost are bundled into one action.

We crossed each night with the same eight synthetic tiles and sampled 64 registered texel centres per tile. Within each tile each loss uses all 32,768 night-site pairs. The ten-second replay checks sensitivity on the same nights, with its own reference material evaluated at its own states. There is no model fit or new held-out data in this analysis.

## Endpoint and interaction errors

E is the mean squared error across the four endpoints. I is the mean squared error of the signed interaction. Each normal error uses squared vector length. Roughness uses a squared scalar difference. The six pairwise error products give the cross term C, with I = 4E + C. A negative C means errors partly cancel when computing the interaction.

Differences below are the anchored basis minus the full sixteen-map control, averaged equally across tiles, in unscaled squared units. The three counts give the number of tiles where endpoint loss rose, interaction loss fell and both occurred together. Only the two-second normal comparison is primary.

| Step (s) | Channel | ΔE | ΔI | ΔC | Higher E | Lower I | Both | Rule |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 2 | normal | +6.721530e-07 | -1.894662e-07 | -2.878078e-06 | 7 | 6 | 5 | no reversal |
| 2 | roughness | +6.462970e-07 | -7.967832e-07 | -3.381971e-06 | 4 | 6 | 2 | no reversal |
| 10 | normal | +6.623579e-07 | -1.879980e-07 | -2.837430e-06 | 7 | 6 | 5 | no reversal |
| 10 | roughness | +6.356472e-07 | -7.946997e-07 | -3.337288e-06 | 4 | 6 | 2 | no reversal |

At two seconds the pooled normal endpoint loss rose from 2.7243 to 3.3964 millionths. Four times the increase was 2.6886 millionths. The cross term fell by 2.8781 millionths, more than offsetting that increase. The resulting interaction loss fell from 3.0010 to 2.8116 millionths. The identity accounts for the difference but does not identify its physical cause.

The three exceptions were informative. On tiles 72814 and 72817 both errors rose. On tile 72820 both fell. No tile tied on either measure. The ten-second comparison produced the same counts. No decoded endpoint required a normal or roughness repair.

Adjacent-key change error and the four-endpoint interaction test different properties. The earlier consistency across all eight tiles did not carry over to the joint criterion here. The two studies also use different sampling and loss summaries, so their difference cannot be attributed solely to the separation between frost levels.

[All scores and repair counts](replay.txt) include five serialized methods and an uncompressed interpolation diagnostic. In that report offset denotes the anchored basis with three directions, anchored denotes three direct maps with a known clear state, and full denotes sixteen independently encoded maps. The primary pair uses 73,896 and 393,600 bytes per tile respectively. This comparison does not equalize storage. It tests whether the two error measures rank these particular encodings differently.

## How to check the calculation

Run `python texture/test_contrast.py`, `python texture/test_registered.py` and `python texture/test_replay.py` for the algebra, damaged payloads and toy cases. Then run `python texture/replay.py` and `python texture/check_replay.py` from the package root.

The [two readers](registered.py) share the packed bytes. One reconstructs the sixteen keys before interpolation. The other decodes the block selectors separately and interpolates coefficients or direct keys before reconstruction. Both restore the unit normal only after interpolation. The registration check records the expected phase, layout and payload digests when encoding. It detects changes during handoff. It cannot establish the physical correctness of the source.

The [replay](replay.py) checks the analytic targets against a calculation that separates site and frost terms. The [loss calculation](branch_loss.py) uses six pairwise products and a difference of action effects. A second calculation groups errors by sign and differences weather effects first. The [report checker](check_replay.py) also checks five deliberately damaged versions. Agreement is required to 10⁻¹² absolute in the original units.

Both the training histories and the synthetic tiles were studied previously. These measurements isolate the material response conditional on known synthetic states. They cannot establish real ice behaviour, perceptual quality, time integration accuracy or the value of a new weather predictor.
