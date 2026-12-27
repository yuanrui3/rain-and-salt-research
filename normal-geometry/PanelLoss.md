# Faint effects account for little energy but much apparent drift

The [three-lamp ring](PanelQuant.md) rounded each endpoint intensity to a byte. On these synthetic fields it lost more than half of the nonzero differences between weather orders. The lost chords carried only 2.28–2.37% of total squared chord length. Yet sites decoded as zero on just one schedule accounted for **31–42% of the reconstructed squared drift** between schedules. A weak signal and an unstable measurement can coexist.

Each row compares 2,624 registered sites. At each site the chord is the difference of two unit shading normals for different weather orders. Drift is the length of the difference between the two schedules' chords. RMS uses all sites. The two visibility columns count sites with chords longer than 10⁻¹² on both schedules but a nonzero decoded chord on only the indicated schedule.

| Arm | Frost | Both present | Early only | Late only | Original RMS | Byte RMS | Share of byte squared drift |
|---|---|---:|---:|---:|---:|---:|---:|
| both | byte | 1,584 | 9 | 17 | .000120338 | .000736953 | 31.18% |
| both | continuous | 1,616 | 15 | 17 | .000057101 | .000719968 | 40.20% |
| main | byte | 1,584 | 6 | 22 | .000101932 | .000711781 | 35.99% |
| main | continuous | 1,616 | 15 | 16 | .000055255 | .000692302 | 42.12% |

The median lost chord was .000249–.000281 long, compared with .004597–.004659 for retained chords. No input lengths fell in (0,10⁻¹²], and no absent chord decoded as present. In two or three one-schedule detections per row both true lengths exceeded 1/255. That is a scale comparison, since the quantizer acts on projections. No one-schedule detection had exactly identical underlying chords. We therefore cannot attribute the switch to rounding an unchanged chord.

The [plan](PanelLossPlan.md), [full counts](panel-loss.txt), [calculation](panel_loss.py) and [scalar check](test_panel_loss.py) use the same training pairs as the ring comparison. A zero here describes three quantized responses. It cannot establish disappearance in the simulated material, human perception or a physical surface.
