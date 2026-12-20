# A one-code change reached the material, attenuated by sparse coverage

In the [constructed threshold crossing](Near.md), both materials passed the [specified numerical test](https://github.com/yuanrui3/rain-and-salt-research/blob/40e1115b32e75fd807f49f546d94f8e9e9217686/reachable/Transmission.md). With the ten-second mask at 20 bisections, rounding produced about 7 × 10⁻⁷ roughness drift and 1.3 × 10⁻⁷ normal drift. Both exceeded continuous drift by more than 10⁻¹². The same one-code step with full coverage gave roughly 0.00158 and 0.00029. The small coverage weight strongly attenuated the effect.

## Twenty bisections

The starting heats differ by about 9.54 × 10⁻⁹ mm ice equivalent. Differences below are byte RMS minus raw RMS for each channel. A pass requires both byte values and both increases to exceed 10⁻¹². The two-second mask gave the same result as the ten-second mask here. Both open cases passed. Both closed cases were zero and failed as expected. The separate pair that stayed on one side of the threshold gave zero byte drift under all masks.

| Gate | Model | Left | Right | Rough raw | Rough byte | Increase | Normal raw | Normal byte | Increase | Pass |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 10s | reference | 0.00044292 | 0.00044292 | 1.2336e-14 | 7.0093e-07 | 7.0093e-07 | 2.2671e-15 | 1.2881e-07 | 1.2881e-07 | yes |
| 10s | neural | 0.00044292 | 0.00044292 | 1.2336e-14 | 7.0108e-07 | 7.0108e-07 | 2.2322e-15 | 1.2683e-07 | 1.2683e-07 | yes |
| 2s | reference | 0.00044292 | 0.00044292 | 1.2336e-14 | 7.0093e-07 | 7.0093e-07 | 2.2671e-15 | 1.2881e-07 | 1.2881e-07 | yes |
| 2s | neural | 0.00044292 | 0.00044292 | 1.2336e-14 | 7.0108e-07 | 7.0108e-07 | 2.2322e-15 | 1.2683e-07 | 1.2683e-07 | yes |
| open | reference | 1 | 1 | 2.7865e-11 | 0.0015825 | 0.0015825 | 5.1185e-12 | 0.00029081 | 0.00029081 | yes |
| open | neural | 1 | 1 | 2.7871e-11 | 0.0015829 | 0.0015829 | 5.0398e-12 | 0.00028634 | 0.00028634 | yes |
| closed | reference | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |
| closed | neural | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |

## Why the gate matters

Write M(f,g) for one site's material output at frost f and gate g. The threshold construction has code pairs (1,0) and (1,1). The left input is the same under both schedules. Subtracting the two left-minus-right contrasts therefore gives exactly

    M(1/255, g_right) − M(0, g_right).

Only the right gate controls this jump. The [material readout](surface.py) clips the roughness detail coefficient between −1.5 and 1.5. At one code the outer roughness clamp is inactive, so every site must gain between (0.42 − 0.16 × 1.5) g_right / 255 and (0.42 + 0.16 × 1.5) g_right / 255 in roughness. The corresponding bound on the magnitude of the normal change is 0.14 √2 × 1.5 g_right / 255. Normalizing the tilted vector can only reduce its distance from the flat unit normal. We checked all three bounds and reconstructed the byte result directly from just the two right-site evaluations.

The gate comes from a separate replay with fixed updates of ten or two seconds. Each starting heat has its own gate, held constant across the two schedules. The two finite replays use the earlier mask function, including its separate coverage byte. Open and closed gates isolate the effect of attenuation. The frost in the tested schedules is evaluated after two discrete steps, independently of the replay used for the gate.

## Verification

The [design](Transmission.md) fixes the sites, controls and comparisons. The [runner](transmit.py) checks the two finite-step replays against exact rational updates and the independent geometric sum for liquid heat. It verifies material outputs by scalar and vector implementations and compares both orders of subtraction. Each reported value is a root mean square over 16 fixed sites, using the Euclidean length of each normal contrast before aggregation. The [full table](transmission.txt) includes all 40 cases. These are arithmetic differences on a synthetic material. No comparison to a physical camera, perceptual threshold or observed weather frequency was made.

From the repository root, run

```sh
python -B reachable/test_nearby.py
python -B reachable/test_transmission.py
python -B reachable/transmit.py
python -B reachable/check_transmission.py
```

Compare the third output with [transmission.txt](transmission.txt).
