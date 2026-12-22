# The order advantage survived cylindrical bending

The [primary test](BendPlan.md) passed for both materials. Across the entire range of bends from −180° to 180°, the gain in mean squared projected normal-response error stayed positive for every shared world axis. The earlier [site-specific reversal](SiteResults.md) allowed each sample to choose its own axis. The cylindrical patch ties those choices together through its tangent frames.

For the 121 two-second collisions, even the neural material retained a minimum gain above 7.92 × 10⁻⁷. This is a difference in squared error, with no established visual threshold.

The angle is the first minimizing grid sample. The lower and upper endpoints enclose the minimum gain over continuous bends and all axes. The allowance covers interpolation between adjacent samples.

| Seconds | Material | Nights | Grid angle ° | Flat | Allowance | Lower | Upper |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | reference | 121 | -2.8125 | 8.22309E-7 | 7.09687E-10 | 8.0394E-7 | 8.0466E-7 |
| 2 | reference | 391 | -0.703125 | 1.18917E-6 | 1.57220E-9 | 1.18280E-6 | 1.18439E-6 |
| 2 | reference | 512 | -1.40625 | 1.10417E-6 | 1.36833E-9 | 1.09690E-6 | 1.09827E-6 |
| 2 | neural | 121 | -2.109375 | 8.09991E-7 | 7.06812E-10 | 7.9270E-7 | 7.9342E-7 |
| 2 | neural | 391 | -0.703125 | 1.16702E-6 | 1.56671E-9 | 1.16095E-6 | 1.16253E-6 |
| 2 | neural | 512 | -0.703125 | 1.08440E-6 | 1.36344E-9 | 1.07758E-6 | 1.07896E-6 |
| 10 | reference | 121 | -2.109375 | 9.27287E-7 | 8.70038E-10 | 9.0923E-7 | 9.1011E-7 |
| 10 | reference | 391 | -0.703125 | 1.16054E-6 | 1.54314E-9 | 1.15443E-6 | 1.15598E-6 |
| 10 | reference | 512 | -1.40625 | 1.10684E-6 | 1.38404E-9 | 1.09972E-6 | 1.10111E-6 |
| 10 | neural | 121 | -2.109375 | 9.14235E-7 | 8.67027E-10 | 8.9710E-7 | 8.9798E-7 |
| 10 | neural | 391 | -0.703125 | 1.13788E-6 | 1.53759E-9 | 1.13208E-6 | 1.13363E-6 |
| 10 | neural | 512 | -0.703125 | 1.08653E-6 | 1.37906E-9 | 1.07975E-6 | 1.08114E-6 |

The 121 collisions and 391 remaining nights form the full 512 synthetic training pairs. Replays share those pairs. The [scorer](bend_score.py) checks trace invariance, earlier flat and site values and direct projections at each grid minimum. See the [archive](bend.txt). Bounds use floating-point arithmetic. The test covers aligned cylindrical patches and linear projections. Arbitrary curved surfaces, shadows and appearance in rendered images remain untested.
