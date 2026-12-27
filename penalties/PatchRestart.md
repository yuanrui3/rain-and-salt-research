# When a record must restart the physics

The [midpoint calculation](PatchBits.md) permits a different optimal prediction for each output. We now require one admitted initial state per message and run that state through the same 184-minute cold event. With an error cap of one level the maximum rose from 20 to 29 messages. Both fit in five bits. Eight of the 26 families individually needed an extra bit. A [normal check](PatchNormal.md) asks what the same representatives preserve in another channel.

| Error cap | Physical centres min / median / max | Maximum bits | More messages | More bits |
|---:|---:|---:|---:|---:|
| 0 | 1 / 1,015.5 / 6,355 | 13 | 0 | 0 |
| 1 | 1 / 4.5 / 29 | 5 | 19 | 8 |
| 2 | 1 / 2 / 10 | 4 | 13 | 8 |
| 4 | 1 / 1 / 5 | 3 | 1 | 1 |
| 8 | 1 / 1 / 3 | 2 | 0 | 0 |
| 16 | 1 / 1 / 2 | 1 | 0 | 0 |

For the first uncovered state choose the rightmost feasible representative. Each output increases weakly with initial rime, so replacing any centre covering that state by this representative cannot lose coverage to its right. Repeating gives a minimum cover. Conversely any midpoint group at tolerance t can restart at its first candidate with error at most 2t by the triangle inequality. All families passed this check.

The [independent prefix calculation](test_patch_restart.py) solves from the other end. For a final candidate find the leftmost admissible representative and then the earliest state it covers. The remaining prefix is as short as possible. Every returned cell was also checked directly. The message counts exclude candidate dictionaries and side information. We measured neither physical fidelity outside the sampled outputs nor storage cost for a deployed decoder.

[Plan](PatchRestartPlan.md) · [Computation](patch_restart.py) · [Results](patch-restart.txt). The final columns report maximum bit increase and number of failures of the doubled-tolerance guarantee.
