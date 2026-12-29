# A new camera can miss a change in the material

**In one constructed layout the fourth camera distinguished highlight width but missed a reversal of surface tilt. In another it saw the tilt reversal but could not separate width from brightness.** We tested the measurement design with invented directions. A separate metadata check disqualified the clay sequence under our fixed rules.

[Plan](Plan.md) · [Geometry and allocation code](screen.py) · [Tests](test_screen.py) · [Output](results.txt)

## A control for each channel

We used a simple reflection lobe with five adjustable quantities. Each row of the derivative matrix reports how the predicted signal at one light and view changes with diffuse brightness, highlight amplitude, log exponent and two tilt components. The exponent changes the width of this lobe. We ask whether its derivative can be distinguished from a mixture of the brightness derivatives. Then we ask whether both tilts add independent directions of change.

| Constructed layout | Fit ranks | Held camera ranks | Opposite transverse tilts distinguishable in held view? |
|---|---|---|---|
| Lights and cameras in one plane | 2, 3, 4 | 2, 3, 4 | No |
| Lights spread across azimuths and elevations | 2, 3, 5 | 2, 3, 5 | Yes |
| Same spread for fitting, one elevation around the held view | 2, 3, 5 | 1, 1, 3 | Yes |

Each triple gives the ranks for the first two, first three and all five columns. All three tested exponents gave the same ranks. In the planar case, changing the sign of the out-of-plane tilt leaves all relevant dot products unchanged. In the last case, the held camera looks straight down. Both incidence and the angle between the normal and the halfway vector are constant on the ring. The first three columns are proportional. More samples around that ring cannot separate their effects. Full rank at one point still leaves possible ambiguities at other parameter settings.

Analytic derivatives agreed with central differences within 1e-7. We removed a deliberately exchanged light and view from the fitting set at every time in the first two designs. The code also rejected 25 malformed inputs. This includes checks of the clock, channel convention and calibration metadata. A source label cannot prove that a calibration was independent.

[A three-ring follow-up](ThreeRings.md) keeps 12 lights and varies the spacing between rings. Three distinct rings recover all five columns in exact arithmetic. At 0.01° spacing the numerical screen still lost the width column at every tested exponent.

## Separating time from direction

The four-camera layout with varied lighting gives 32 eligible fitting queries and 12 held queries per scan. These are directions, not independent physical repeats.

* **Same-time view prediction** uses all 30 scans from the three fitting cameras. All 360 queries to camera 4 are held out.
* **Future prediction** uses 480 fitting queries in scans 1–15. It withholds every later measurement, scoring only the 180 later camera 4 queries. Twelve camera 4 readings at scan 15 are reserved solely for scoring changes. They cannot initialize a predictor.

The allocation routine requires width sensitivity and a declaration that within-scan changes are bounded. It declines to allocate a width test when that evidence is missing. This declaration is simulated in the tests. A positive rank check supplies no timing, measurement noise or physical calibration evidence. The plan uses patch averages, which cannot test a pattern moving across a surface.

## Clay metadata

After fixing the [screen](Plan.md), we inspected the clock and geometry in Columbia’s clay sample 26. The interval between the first and last scan timestamps was 8,709 seconds. Twenty gaps lasted 300 seconds and nine lasted 301. The four cameras shared one exposure schedule. The directory contained all 120 expected measurement files.

**Stop before fitting.** The upper-hemisphere requirement failed. Of the distinct light vectors, 52 had nonpositive z. The 30 scans also had different ordered light lists, with 330–333 entries per camera file. We independently recounted the times, list lengths and direction failures. The checker neither flipped axes nor removed inconvenient rays. We made no rank or reflectance claim on these observations. A new design would need verified axis conventions, angular matching across scans and independent evidence of within-scan stability. Cement remains unopened.

The [optional checker](clocks.py) accepts the original clay ZIP on standard input, verifies its digest, skips intensity values and ignores fitted parameters. Under the [provider’s research terms](https://www1.cs.columbia.edu/CAVE/databases/tvbrdf/download.php), a researcher with that file can run `python -B drying/clocks.py < sample26.zip` and compare with the [aggregate report](metadata.txt). The public runner uses invented records only, including a midnight crossing and malformed inputs. The initial parser assumed a two-digit year from the header. The records use four digits. We corrected that parser before checking the fixed criteria.

## Reproduce

Run `python -B drying/test_screen.py` from the repository root with NumPy and assertions enabled. The code consumes canonical metadata and has no archive reader. The [source documentation and conditions](https://www1.cs.columbia.edu/CAVE/databases/tvbrdf/download.php) informed the proposed design. No third-party data enter these tests.
