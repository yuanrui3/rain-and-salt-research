# Adding normals saved one location at the cost of 23 more readings

To recover the past shift with the surface label hidden, roughness alone needed nine sites. Adding all three normal components brought that down to eight. This changes the number of signed component differences per visit from **9 to 32** before any site disappears. The normals alone failed even with all 16 locations. A [follow-up](SparseNormals.md) kept roughness at eight sites and added normals at only two, recovering the shift with 14 readings.

The [plan](PhaseChannelsPlan.md) keeps the [same synthetic walks and four phases](HiddenPhase.md). The decoder must tolerate one known missing site at each visit. If a site disappears, all its components disappear together. The observations are differences between the rounded codes for depths 128 and 127 after a common past shift and known unit motion.

## All 65,536 choices of sites

R uses roughness, N uses the three tangent-space normal components and NR uses both. The known task supplies the phase and asks for the shift. The shift task hides the phase. The joint task asks for both labels. Readings count components at the minimum number of sites, before a loss.

| Channels | Task | Valid panels | Sites | Sets at minimum | Readings | First minimum panel |
|---|---|---:|---:|---:|---:|---|
| R | known | 4944 | 9 | 111 | 9 | 0 1 2 3 4 5 9 13 15 |
| R | shift | 3774 | 9 | 11 | 9 | 0 1 2 3 4 5 9 13 15 |
| R | joint | 3774 | 9 | 11 | 9 | 0 1 2 3 4 5 9 13 15 |
| N | known | 0 | — | 0 | — | — |
| N | shift | 0 | — | 0 | — | — |
| N | joint | 0 | — | 0 | — | — |
| NR | known | 14861 | 7 | 23 | 28 | 0 1 2 3 4 8 13 |
| NR | shift | 12281 | 8 | 144 | 32 | 0 1 2 3 4 5 7 8 |
| NR | joint | 12271 | 8 | 139 | 32 | 0 1 2 3 4 5 7 8 |

Adding channels preserved every successful roughness design. It also introduced ten designs that recover the shift but fail to recover the phase, five of them at the eight-site minimum. Thus the earlier coincidence of the two tasks depended on the observation channels.

## A failure with all normal components

On phase 100 compare shifts −16 and −5. At offsets 0, −1 and −2, remove sites 13, 10 and 12 respectively. At every visit the remaining 15 sites give identical normal differences for the two shifts. Supplying the phase cannot help because the two candidates already share it. This same example defeats all three normal-only tasks.

## Numerical checks and scope

We used [eight-bit component rounding](JointPlan.md) before taking differences. Across four phases, 38 depth codes from 109 through 146 and 16 sites, each component had 2,432 values. For each of x, y, z and roughness, zero values were within 10⁻¹² of a rounding boundary in original units, including zero exact ties. The independent reconstruction agreed within 10⁻¹² and gave zero different codes.

Run `python -B contact/test_phase_channels.py`. The [search](phase_channels.py) uses exact rational rounding of binary64 outputs and filters site subsets. The [check](test_phase_channels.py) rebuilds the neural field and normalizes the slopes separately, uses decimal rounding, and checks every panel by intersecting sets of designs. It projects the failure example after each loss.

The counts concern registered sites on four inspected synthetic surfaces. They measure neither storage bytes nor visible detail. The decoder receives exact differences, known motion and the locations of losses. Unregistered camera footage need not provide these observations.
