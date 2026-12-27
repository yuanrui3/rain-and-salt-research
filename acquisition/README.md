# When the solver and the lights use different clocks

**Changing the light order changed the measured history effect even when the physical solver stayed fixed.** With the frozen neural material, this difference was 0.000510 RMS. For scale, switching the solver from one to four updates while observing all lights simultaneously gave 0.001311 RMS. These two differences are vectors over the same sites and lights. Their lengths cannot be added to predict the combined error.

[Design](Plan.md) · [Implementation](study.py) · [Scalar check](verify.py) · [Full results](results.txt)

## What was crossed

Two weather events arrive in opposite orders. Next comes 40 minutes of the same weather, integrated in one step, four equal steps or continuously. Each branch then evolves continuously from the saved state. We compare the histories two minutes later. The ideal observation samples all four lights at that instant. The sequential observations sample at offsets −105, −35, 35 and 105 seconds in either order. Each query starts from the saved state. Acquisition cannot change the evolution.

Ice stays thicker than 1.6 mm here, so thickness no longer modulates frost. Rime carries the history signal. The signed A-first minus B-first rime difference is −0.066814 with one step, −0.071815 with four and −0.073113 with continuous evolution. The four-minus-one change of −0.005001 remains even with simultaneous observation. At 16 fixed sites the neural material gives RMS drift of 0.001887 in roughness and 0.000269 in the normal response vector. The analytic material gives 0.001885 and 0.000270.

## What a comparison would see

Subtract the B-first image from the A-first image at each site and light. Subtract that signed response under one step from its counterpart under four. Call this second difference G when all lights refer to the target time. The error column measures RMS distance **from G**, before averaging across lights. A small change in the magnitude of drift can hide a larger error in the individual entries.

| One-step order | Four-step order | Analytic drift | Analytic error | Neural drift | Neural error |
|---|---|---:|---:|---:|---:|
| Simultaneous | Simultaneous | 0.00131294 | 0 | 0.00131148 | 0 |
| Forward | Forward | 0.00131763 | 0.00005134 | 0.00131603 | 0.00005129 |
| Reverse | Reverse | 0.00131183 | 0.00005125 | 0.00131052 | 0.00005120 |
| Forward | Reverse | 0.00135566 | 0.00043180 | 0.00135538 | 0.00043053 |
| Reverse | Forward | 0.00140960 | 0.00043191 | 0.00140638 | 0.00043064 |
| Average of the two crossed differences | | 0.00131373 | 0.00000106 | 0.00131228 | 0.00000106 |

The average uses signed entries before the RMS. A [weight sensitivity check](SweepBalance.md) quantifies the effect of unequal averaging. It equals the average of the two same-order differences because each schedule occurs once with each light order. It had smaller error than either crossed difference, with a residual above zero. **No entry reversed sign and no entry tied** at the specified tolerance in either mode. We did not demonstrate a false reversal. Against the continuous solution, simultaneous neural response error fell from 0.001688 to 0.000376 as the solver took more steps. The analytic errors were 0.001690 and 0.000377.

## Scope and verification

This is one synthetic history pair. The 64 site and light combinations share it. The neural material uses a training phase and continuous frost. Both materials use the same invented lighting response. No learned state model, surface motion, unseen storm or real camera was evaluated. The ordering effect in this test does not establish its size in a capture rig. A [separate test](Speed.md) asks when reversing the sweep still helps after quantization.

Run `python acquisition/study.py` and `python acquisition/verify.py` from the repository root. The first checks physical state, light calculations, assignment of times, nulls, read independence and signed contrasts. The second reconstructs all 56 numerical entries with scalar formulas, including the network forward pass, using the same published weights and phase generator. The scalar check does not import the study or simulator.
