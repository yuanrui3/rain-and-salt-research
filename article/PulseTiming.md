# What should a save remember before a future action?

Imagine saving a pond before a player chooses when to warm it. The ice is just thick enough that a small difference in the starting heat can decide whether the pulse melts everything. In our synthetic example, this decision controls whether the surface keeps all its rime or loses it.

**The right amount of memory depends on what the action does, how precisely its time is known and which errors count.** Each question below changes one of those conditions.

## Does the physical rule create a sharp decision?

At −4 °C we compared two initial heats separated by 2 × 10⁻¹² mm of ice equivalent. With a pulse at minute 30, the resulting coverage and frost symbols differed at 351 of 541 timestamps. Without a pulse the two sequences were identical. They were also identical if every pulse cleared the rime. The first difference under the binary rule came at 2,710 seconds, over 15 minutes after the action.

We then [let rime survival scale with remaining ice](../heat-action/DelayedFraction.md). In the particular 32-bit heat cell containing the melt threshold, every initial heat now gave the same symbol sequence. In the corresponding 16-bit cell two timestamps could still vary. These statements concern selected cells at −4 °C. Neither retention rule has been calibrated against real melting.

## Is the goal to protect every trajectory or the average one?

Keep the binary rule and restrict attention to a two-millisecond interval around minute 30. One number q describes the initial heat. A pulse before q or exactly at q melts all the ice. A later pulse preserves some. The [two possible sequences](../heat-action/PulseMenu.md) disagree at 351 stamps throughout this interval.

With 2,000 possible pulse times, **2,001 distinct save messages** let the decoder answer every choice exactly. Store how many menu times are at or before q. If two different counts share a message, some later choice forces the decoder to give the same answer for opposing outcomes. One input must then incur at least 176 wrong stamps. If the player may pick any real time in the interval, [no finite message alphabet](../heat-action/DelayedTime.md) avoids this worst case.

The [mean error](../heat-action/PulseMean.md) tells a different story. Draw q and the pulse time independently and uniformly on this interval. With the exact action time available on load, just 88 possible messages suffice for a mean below one mistake. This counts the initial message only. The decoder already knows the two sequences.

## What changes if only a time bin survives?

Still using 88 messages, now give the decoder only the index of the equal-width bin containing the real action time. Keep the physical action time continuous. The saved code may be optimized for the known clock. The first count to pass the one-mistake goal is 175 bins. At 256 it fails. At 765 bins and every larger count it passes.

![The mean crosses the target repeatedly. The last failure occurs at 764 clock bins.](../heat-action/pulse-clock.svg)

Why can more bins hurt? The decoder must place its decision switches on clock boundaries. With 176 bins the centers of 88 equal save cells line up exactly with those boundaries. With 256 they do not. Doubling a given count always preserves its boundaries. [The exact clock calculation](../heat-action/PulsePeriod.md) distinguishes this nested refinement from arbitrary changes in resolution.

## What to check in another simulator

Keep the initial state fixed while moving the action across the physical threshold. Repeat with a gradual response and with no action. Compare the actual state and the visible output separately. Record what the decoder knows about the time of the action. Test both the largest error and the average over a stated distribution.

Here the outcome is a pair of canonical bytes every ten seconds. A wrong byte does not by itself establish a visible difference. This example gives no estimate of engine storage, play frequency or visual quality.

[Delayed pulse measurements](../heat-action/Delayed.md) · [Clock design](../heat-action/PulseClock.md) · [Check the numbers](test_pulse_timing.py)
