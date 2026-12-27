# What can we learn from a return visit?

At 60 minutes, the two ponds have different coverage bytes and identical material outputs. At 70 minutes, their normals and roughness differ. A test that asks only whether the two visits look the same misses the distinction between what the simulation retained and what the material expressed.

## Follow one difference through the pipeline

In the [pond restart](../normal-geometry/RestartGuide.md), both ponds spent an hour at 3 °C and an hour at 8 °C, in opposite orders. Both saves show liquid water. The pond warmed last stores more heat. Both then experience the same two hours at −3 °C. The table records the first sampled difference between histories at each stage, in minutes and seconds after saving. Sampling starts at zero and repeats every ten seconds.

| What differs | Continuous solver | Ten-second solver |
|---|---:|---:|
| Stored heat | 0:00 | 0:00 |
| Presence of ice | 47:50 | 48:00 |
| Coverage byte | 51:00 | 51:00 |
| Positive mask versus zero mask | 62:50 | 62:50 |
| Both material channels with continuous frost | 62:50 | 62:50 |
| Both material channels with byte frost | 66:50 | 67:00 |

The [state records](../normal-geometry/RestartResults.md) and [registered material scores](../normal-geometry/RestartMaterialResults.md) describe the same two histories. The material needs a positive coverage mask and positive frost. Under continuous dynamics, 11 minutes 50 seconds pass between the first coverage byte and the first positive mask. Quantizing frost adds another four minutes before both material channels distinguish the histories. The gap from first coverage byte to first separation with byte frost spans **95 sampling intervals** under continuous dynamics and **96** under ten-second stepping.

Here a channel separates when its RMS difference across 16 sites exceeds 10⁻¹⁰. Normals use chord distance. These are numerical thresholds. The experiment supplies no camera, display or human detection threshold. The [storage question](../inheritance/QuietFuture.md) also changes with the task. In a separate binary weather example, saving one cell for all future byte queries takes a ten-bit class index. A shared 17-update block that must work for every possible starting cell still requires 17 fixed index bits. Both figures exclude dictionaries.

## Two ways to misread an apparent disappearance

**The record vanished.** In an [isolated contact simulation](../contact/PilotResults.md), sustained clearance began at tick 1507. The small queue evicted the hit record at tick 2700. At tick 3999, the hit still left 209.903 µm more indentation than the miss under both storage policies. The model explicitly preserved deformation. No image was rendered. The public checks can verify the reported chronology against the summary only. They cannot replay the private logs or establish soil recovery in a game.

**The measurement changed.** In a [separate synthetic lighting test](../acquisition/SweepMissing.md), one sweep was missing from one of four branches. Should we drop that sweep from the other three? For the 12 designs that sample every lamp in every slot at full offsets, common deletion reduced the maximum error in each design with continuous frost. It helped in 96 individual losses and hurt in 96. With byte frost it hurt in all 192. These counts apply separately to each material. The target uses the corresponding precision in each comparison.

## What a field test still needs

At a fixed site, record the time of the last load, sustained clearance, any removal from storage, and the independently sampled surface height in both action and control histories. Repeat the observations under two storage capacities. Preserve the raw per-branch heights because an equal shift in both branches cancels from their difference. Acquire registered images at the same times, with lighting and visibility recorded separately. Treat obstructed visits as missing. If the last height difference still exceeds the instrument threshold, report how long it persisted through follow-up and leave recovery time open.

The examples above concern separate systems. No experiment here observes contact, changing surface height and visible recovery together. See the [study protocol](../PROTOCOL.md) and [evidence guide](Evidence.md).
