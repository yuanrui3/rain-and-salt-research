# One extra location saves one scalar reading

For either task with the phase hidden, eight sites require ten signed readings per visit. Nine sites need just nine readings. No design improves on one cost without worsening the other. A reading is the difference of two rounded component values at one location. The [illustrated example](../article/Evidence.md#why-can-one-extra-channel-matter) shows a pair of shifts where losing a single component defeats the design. Costs describe the fixed design before any readings disappear.

| Sites | Readings | One design for both tasks |
|---:|---:|---|
| 8 | 10 | Roughness at 0, 1, 2, 3, 4, 5, 13, 15 plus normal x at 0 and y at 4 |
| 9 | 9 | Roughness at 0, 1, 2, 3, 4, 5, 9, 13, 15 |

## Why this list is complete

1. Fewer than eight sites fail even with [all four components](PhaseChannels.md) at every site. Dropping a component can only remove distinctions.
2. At eight sites, [no assignment of eight or nine readings](FreeComponents.md) works. A [specific ten-reading design](SparseComponents.md) succeeds.
3. [Nine roughness readings](HiddenPhase.md) suffice at nine sites. Every selected site supplies at least one reading. Designs with more sites must therefore use more readings too.

The first design costs less when adding a location costs more than adding one scalar at an existing site. The second costs less when the opposite holds. The designs tie when those two prices are equal. This comparison assumes a fixed positive cost per location plus a fixed positive cost per scalar. Real hardware may fetch multiple components together.

## Scope

A single hidden phase stays fixed throughout each walk. The decoder identifies the past shift alone or both phase and shift. Motion is known and spans at least two units within 16 ticks. [One known site loss](ChangingLoss.md) may change at each visit. The four synthetic phases, 33 shifts, 16 registered locations and component quantization remain fixed. These results concern exact observations. They do not establish that a camera can recover the signals.

Run `python -B contact/test_panel_frontier.py` to check the two designs against all pairs of candidates, verify the lower bounds and rebuild the cost comparison.
