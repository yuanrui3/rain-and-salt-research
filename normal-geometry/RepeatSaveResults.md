# Timing error after repeated liquid reloads

The [protocol](RepeatSavePlan.md) fixes the cooling law and 45,251 inputs. Signed errors are predicted minus reference coverage time in seconds. The last two columns compare observations on the ten-second grid.

At maximum heat, the countdown is 4503.471065180 seconds. The largest zero-based clock index is 45034 of 45247 available levels.

| Interval (s) | Policy | Minimum | Maximum | Max absolute | RMS | First worst index | Changed ticks (count of inputs) | Largest shift (ticks) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 10 | Once | -0.039200158 | 0.064494137 | 0.064494137 | 0.000406398 | 45247 | 0 | 0 |
| 10 | Repeat | -0.648536363 | 0.366281076 | 0.648536363 | 0.146935639 | 38435 | 664 | 1 |
| 10 | Clock | -0.049998881 | 0.050000000 | 0.050000000 | 0.028863543 | 45247 | 163 | 1 |
| 60 | Once | -0.039200158 | 0.064494137 | 0.064494137 | 0.000406398 | 45247 | 0 | 0 |
| 60 | Repeat | -0.768968541 | 0.570461353 | 0.768968541 | 0.162708523 | 40523 | 629 | 1 |
| 60 | Clock | -0.049998881 | 0.050000000 | 0.050000000 | 0.028863543 | 45247 | 163 | 1 |
| 600 | Once | -0.039200158 | 0.064494137 | 0.064494137 | 0.000406398 | 45247 | 0 | 0 |
| 600 | Repeat | -0.274343898 | 0.265004419 | 0.274343898 | 0.060658106 | 43234 | 222 | 1 |
| 600 | Clock | -0.049998881 | 0.050000000 | 0.050000000 | 0.028863543 | 45247 | 163 | 1 |

At ten seconds, repeated heat rounding exceeded the 0.065 second single-reload ceiling.

## Original warm histories

| Interval (s) | Policy | First hour | Reference (s) | Replayed (s) | Error (s) | Shift (ticks) |
|---:|---|---|---:|---:|---:|---:|
| 10 | Once | Mild | 3773.791901886 | 3773.786058126 | -0.005843760 | 0 |
| 10 | Once | Strong | 3058.048947466 | 3058.090700806 | 0.041753340 | 0 |
| 10 | Repeat | Mild | 3773.791901886 | 3773.616204118 | -0.175697768 | 0 |
| 10 | Repeat | Strong | 3058.048947466 | 3058.200337693 | 0.151390226 | 0 |
| 10 | Clock | Mild | 3773.791901886 | 3773.785843556 | -0.006058330 | 0 |
| 10 | Clock | Strong | 3058.048947466 | 3058.085843556 | 0.036896090 | 0 |
| 60 | Once | Mild | 3773.791901886 | 3773.786058126 | -0.005843760 | 0 |
| 60 | Once | Strong | 3058.048947466 | 3058.090700806 | 0.041753340 | 0 |
| 60 | Repeat | Mild | 3773.791901886 | 3773.233778855 | -0.558123031 | 0 |
| 60 | Repeat | Strong | 3058.048947466 | 3058.109657944 | 0.060710478 | 0 |
| 60 | Clock | Mild | 3773.791901886 | 3773.785843556 | -0.006058330 | 0 |
| 60 | Clock | Strong | 3058.048947466 | 3058.085843556 | 0.036896090 | 0 |
| 600 | Once | Mild | 3773.791901886 | 3773.786058126 | -0.005843760 | 0 |
| 600 | Once | Strong | 3058.048947466 | 3058.090700806 | 0.041753340 | 0 |
| 600 | Repeat | Mild | 3773.791901886 | 3773.781755314 | -0.010146572 | 0 |
| 600 | Repeat | Strong | 3058.048947466 | 3058.067338183 | 0.018390716 | 0 |
| 600 | Clock | Mild | 3773.791901886 | 3773.785843556 | -0.006058330 | 0 |
| 600 | Clock | Strong | 3058.048947466 | 3058.085843556 | 0.036896090 | 0 |

Clock assumes known constant cooling. These results concern the continuous synthetic cell until freezing, followed by an exact delay. They do not certify a restart on ice or under changing weather. Run `python normal-geometry/repeat_save_score.py`.
