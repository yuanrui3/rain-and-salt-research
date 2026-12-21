# A particle track and a fixed surface site give different slopes

At 7.5 cm from an impact, one published fit puts a hypothetical grain’s starting radius at 7.288 cm. It would travel 2.12 mm to reach the site. If we draw the fitted rise at each grain’s **starting** location, we get a normal tilt of 2.355°. Moving the grain and correcting for the change in spacing gives 3.011°. These angles describe a constructed sheet. No instrument measured those normals.

[Design and formulas](Plan.md) · [Calculation](sheet.py) · [Independent checks](test_sheet.py) · [All sites](sheet.txt) · [Figure code](view.py)

![The power fit gives 2.355 degrees on the initial grid, 2.659 after moving the grain and 3.011 after adjusting its spacing. The relative importance of transport and choice of fit changes with radius.](site.svg)

## What the experiment observed

[Neiderbach et al., §§2–3](https://arxiv.org/pdf/2207.02897#page=4) identified impact in high-speed footage and tracked individual grains on sand. They measured displacement relative to the starting position. Their [tracking results and Fig. 5](https://arxiv.org/pdf/2207.02897#page=8) show that grains could move partway back after peak motion and still end farther out and higher. Six videos covered three impact experiments. The authors flag uncertainty in the camera angle for vertical motion. They restricted plotted trajectories to times before ejecta interfered.

We use the nominal power and exponential fits to the **final** displacements in [Tables 4 and 5](https://arxiv.org/pdf/2207.02897#page=10). The radial observations come from both types of camera view. The vertical observations come from the side views. We impose a common surface, a common time and radial symmetry for this calculation. Separately fitted displacements do not establish those properties. In particular, one tracked grain can slip over a neighbour or become invisible.

## From displacement to tilt

For a grain initially at radius r, let its final position in a radial section be (r + u(r), h(r)). The fits give outward motion u and vertical motion h. Both u curves are decreasing and convex on this interval. For a power with exponent −p the second derivative is p(p+1)u/r². For an exponential of length L it is u/L². Thus the spacing factor 1+u′ is smallest at 7 cm, where it is 0.856221 for the power fit and 0.873027 for the exponential. Both are positive. Every queried site has a unique starting radius in the interval.

At a fixed final radius x, solve x = r+u(r). The slope is h′(r)/(1+u′(r)). Moving the grain but keeping h′(r) ignores how much its neighbours moved. Using h′(x) loses both corrections. In the 7.5 cm power example, adjusting the spacing accounts for 53.7% of the tilt difference. The correction to height at the same site is only 0.093 mm. Neither the number of printed digits nor a derivative of a smooth fit establishes measurement precision.

## Which choice mattered more?

Each entry below is an absolute difference in tilt, in degrees. The first two columns compare the full calculation with h′(x) for one fit at a time. The third compares the two fully transported fits.

| Final site (cm) | Omit motion in power fit | Omit motion in exponential fit | Change fit |
|---:|---:|---:|---:|
| 7.5 | 0.656894 | 0.625342 | 0.220907 |
| 8 | 0.329332 | 0.370835 | 0.351477 |
| 9 | 0.100245 | 0.136110 | 0.313034 |
| 10 | 0.036019 | 0.051651 | 0.205858 |
| 11 | 0.014514 | 0.019964 | 0.116150 |
| 12 | 0.006382 | 0.007798 | 0.053677 |
| 13 | 0.003010 | 0.003065 | 0.013812 |
| 13.5 | 0.002114 | 0.001925 | 0.000329 |

Ignoring motion mattered more at 7.5 and 13.5 cm for both families. Switching fits mattered more at the five sites from 9 to 13 cm. At 8 cm the answer depended on the fit. The outermost differences were all below 0.003°. No observations support choosing between those tiny differences. We infer no transition radius between sites.

A [retrospective map offset check](Offsets.md) kept the fits fixed and moved the queries. At 7.7 cm both models gave the larger difference to ignoring motion. At 8.3 cm both gave it to changing fits. The shifted 7.2 cm site lacked a supported inverse.

## Implication for a time skip

A fixed site records whatever occupies it at the return time. A tracked grain records the history of a moving object. A comparison of normals at a fixed site needs either a new survey there or a validated mapping from grain positions, with a visibility check. The impact frame anchors the start of this experiment. The curves supply neither local release times nor an unmarked branch or registered shading targets. They cannot establish how long a footprint lasts.

## Numerical checks

Bisection and fixed-point iteration agreed to 10⁻¹² cm. The first symmetric derivative check at a step of 0.0001 cm missed the 10⁻⁹ degree tolerance by giving a discrepancy of about 2.48 × 10⁻⁹ degrees in the first power case. We kept the tolerance and repeated the check at 0.000025 and 0.0000125 cm. Both passed for all 16 cases, including a separate three-dimensional tangent check. The illustrative linear controls include a monotone map whose simple fixed-point iteration diverges. These checks test computation alone.

A [55-digit decimal calculation](precision.py) used Newton iteration and a series for arctangent. It recovered all 160 nominal printed quantities to half a unit in the final decimal place and all 46 supported decisions including the offset checks. This precision concerns the formulas alone.

Run `python -B transport/test_sheet.py`, `python -B transport/sheet.py`, `python -B transport/view.py`, `python -B transport/offsets.py`, `python -B transport/precision.py` and `python -B transport/test_report.py` from the repository root.
