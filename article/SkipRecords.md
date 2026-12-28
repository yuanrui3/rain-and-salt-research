# What must a time skip remember?

## Exact storage for a clipped state under later player choices

A player leaves a site while the weather keeps changing it. On return, the player asks what would have happened had they intervened. What must the simulator retain to answer exactly? In a one-dimensional model with 64 intervention points, **the choice of when to observe the state changes the storage requirement by 404 bits**. We derive the count, give a matching index and test what remains true if the reader only wants a material label.

### The question determines the record

Let a state be an integer from 0 through N. An ordinary weather step adds or subtracts one and clips immediately. The encoder sees the ordered steps and k designated boundaries. At each boundary, the reader can insert a signed dose from −N to N. The reader supplies the starting state and all k doses after encoding. Both sides know N and k.

The encoder can merge histories precisely when they return the same answer for every allowed query. If two histories disagree anywhere, that query requires different records. Conversely numbering the distinct response functions suffices. For M responses the exact fixed width is the bit length of M−1. This is a worst-case count for one scalar. It excludes metadata, shared tables and computation. Simply saving a known final byte solves a much narrower problem.

### Counting final answers

A weather sequence with no intervention acts as a clipped ramp. Its rising edges are consecutive, since each new shift can only remove an end of the rising interval. Conversely one can construct any such ramp by shifting down to set its start, saturating from above to set its width, then setting the output floor. For a byte there are 5,559,936 ordinary transfers.

The useful simplification is to subtract the minimum from each response. Call the result a shape. For example, two histories may differ by an additive offset at every query. When another action is available, its dose and the following ramp's start can absorb that offset.

Let A count shapes and B sum their unused spans, the cap minus the range width of each shape. Each shape can be translated to every valid floor, so the number of absolute responses is A+B. Initially A=1+T and B=N+Q−T, where T and Q sum the integers and their squares from 1 to N.

After one additional intervention the counts obey

    A′ = 1 + T A + N B
    B′ = N + (Q−T) A + (T−N) B.

To see why, vary just the last dose. Unless the suffix erases the state, its output sweeps a ramp. The location of the first rise reveals the preceding shape as a function of all earlier choices, up to a single horizontal shift. For suffix width h, a preceding shape of width w allows exactly 2N−h−w+1 such shifts. The new floor can again be chosen independently. Summing over h gives the recurrence. The [proof](../contact/MarkedSequence.md) includes the erasing case and the limiting rate. A [dense index](../contact/MarkedSequenceCodec.md) recovers one representative history for each response.

### Asking to stop

At a required visit just before an action, the record must also return the depth at that point. This splits the history into two independently recoverable segments. Hold preceding inputs fixed, observe depth y, then use dose x−y to test the second segment at any desired x. Even a constant first segment cannot hide a difference in the next one. Repeating the argument gives a product of segment counts.

| Query at cap 255 | Required bits |
|---|---:|
| No action, final depth | 23 |
| One optional addition of one | 25 |
| One optional addition or subtraction of one | 26 |
| One arbitrary signed dose | 39 |
| 64 arbitrary signed doses, final depth only | 1,053 |
| Same 64 doses, eight evenly spaced visits and final depth | 1,103 |
| Same 64 doses, any one visit selected later and final depth | 1,457 |

The [unit addition](../contact/Marked.md) and [signed unit](../contact/MarkedBoth.md) cases have separate counts because a unit action cannot sweep a whole ramp. When the visit can be selected after encoding, even a request for just one visit forces all intermediate answers to be recoverable. The [placement test](../contact/MarkedVisits.md) also distinguishes fixed schedules with identical rounded bit costs.

How much does partial notice help? If the reader commits to an [odd or even visit](../contact/VisitHint.md) before encoding, the record needs 1,252 bits. A first-half or second-half commitment needs 1,255. Parity achieves the smallest possible worst-case width for a one-bit hint about the index. Counting that bit separately leaves a saving of 204 bits over a completely open choice.

### Asking only for surface appearance

Fix one coordinate and replace final depth by a registered label. Equal labels can hide different depths. Yet one change of label in the last dose sweep still exposes the earlier response shape through the location of that change. For any fixed nonconstant label table, the [exact label count](../contact/MarkedMaterial.md) therefore has the same limiting growth rate in k as the depth count.

We evaluated analytic and learned tables at 221 sites in each of two synthetic phases. For a joint label of one roughness byte and three normal bytes, the median saving was two bits in each setting at both zero and 64 actions. One normal-only table needed no bits in phase 251. Its normal still changed by up to [0.306° in the learned model](../contact/MarkedPlateau.md). Quantization concealed the change.

A record that answers a current appearance query may fail on the next weather step. With 64 choices, supporting [one optional unit step in either direction](../contact/LabelFuture.md) brought the joint label back to 1,053 bits in all 884 site, phase and model combinations. In 261 of them some depths still had identical answers. Rounding erased the storage advantage before every distinction returned.

### Can readings recover the stored state?

The inverse question depends on calibration. In a separate test one uniform frost code from 0 to 217 drove a 16-centre patch. We read roughness at that code and its two clipped neighbours. With an unknown offset of at most one byte level shared over the patch, two centres could identify the code in the original phase. [All 5 two-centre designs](../penalties/PatchTransfer.md) failed separately for each material on both other phases, even with a known phase and the correct lookup table. Using all 16 centres retained identification. Allowing the offset to [vary independently](../penalties/PatchNoise.md) at every reading defeated even the full patch on the original phase.

Among [164 synthetic training pairs](../penalties/PatchSource.md), [13 of the 98 pairs](../penalties/PatchStorm.md) with different final frost codes had identical three-probe roughness bytes across all 16 centres under reference coverage. The count was the same for each material. [The same 13 pairs](../penalties/PatchCollision.md) matched in both. Ten still differed before rounding. The remaining three had no coverage on either branch. At unit coverage the count fell to zero. These probes change only a code at a fixed gate. They do not measure visible differences between images.

Would the two histories keep producing the same readings? We [continued each pair](../penalties/PatchReturn.md) under identical forcing within the pair. During the original thaw all 13 stayed matched at every sampled minute. Under a constructed cold night all 13 separated within 19 minutes in both materials, including the three pairs initially masked by zero coverage. The largest difference reached 30 byte levels. A predictor given only the matched readings and common weather must therefore miss at least one branch by 15 levels at that site and minute. This is a worst case on a selected synthetic sample.

Even retaining exact heat and the three packed bytes left a [restart ambiguity](../penalties/PatchWitness.md). Two constructed rime values gave the same initial observations but produced roughness bytes of 64 and 98 at minute 88. Any prediction from their common inputs misses at least one by 17 levels. The example establishes a limitation of this save format on admissible simulator inputs. Whether the storm generator reaches both states remains open.

For this [finite forecast](../penalties/PatchBits.md), predicting every roughness byte exactly took at most 13 additional bits when the family of possible initial states and prediction tables were free. Allowing an error of one level reduced that maximum to five bits. This conditional bound excludes the storage needed for the tables themselves. Requiring the decoder to [restart the simulation](../penalties/PatchRestart.md) from one admissible state raised the largest number of messages from 20 to 29 at the one-level tolerance. Both maxima fit in five bits, but eight families individually needed an extra bit.

Does the sampling grid hide distinctions? [Filling gaps between rime samples](../penalties/PatchFill.md) raised the largest exact count from 6,355 to 7,547. Two families each needed one more bit. At one level of error all 26 families kept their original lookup and restart counts. A rational sweep reproduced those counts for a specified interpolation between the sampled extremes.

Could a material change reuse the same record? On the sweep, [joint normal and roughness labels](../penalties/PatchRefinement.md) for the analytic material merged states that the learned material distinguished in nine families. The reverse happened in eight. A new record designed for both materials fit in the original bit width for either one. That spare capacity cannot restore distinctions already lost from an old save.

### Scope and checks

We compared complete query tables at small caps with independent enumeration, checked rank inversion and replayed sampled records through cap 65,535. These experiments address an exact response archive under unrestricted clipped shifts. A larger world model may couple sites, retain uncertain forcing or demand approximate images. The counts give no package-size estimate, camera visibility threshold or measured speedup for those settings.
