# When a timing correction reintroduces error

For continuous frost, averaging two opposite light orders reduced timing error in this example. An extrapolation using two sweep speeds improved the average further. With eight-bit frost the same extrapolation made two comparisons worse and tied the third, for both the analytic and neural material.

[Design](Speed.md) · [Code](speed.py) · [All results](speed.txt) · [Physical comparison](README.md)

## The threshold that matters

The four schedule and history combinations warm under the same forcing during the sweep. Their rime decays exponentially. For target frost f and a half-byte boundary b measured in byte units, the crossing time relative to target is (3600/0.55) log(255f/b) seconds. The closest crossing was 47.93 seconds after the target for one step and history AB. The other three were between 58 and 65 seconds away in absolute time.

At half the original offsets the outer exposures are 52.5 seconds from the target. Exactly one of 16 physical reads crosses a byte boundary. At quarter offsets every read stays within the target byte. The narrower sweep then has zero timing error relative to a **simultaneous byte measurement**. This does not imply agreement with continuous frost.

## Neural material

RMS error of the signed image drift, relative to simultaneous observation with the same representation. The mean combines forward and reverse observations before taking the RMS. Extrapolation at scale h uses (4 mean(h) − mean(2h))/3.

| Offset scale | Changed bytes | Continuous mean | Continuous extrapolation | Byte mean | Byte extrapolation |
|---|---:|---:|---:|---:|---:|
| 1 | 4 | 1.0624e−6 | — | 4.9658e−4 | — |
| 1/2 | 1 | 2.6563e−7 | 4.2229e−11 | 4.4383e−5 | 1.0765e−4 |
| 1/4 | 0 | 6.6408e−8 | 2.6393e−12 | 0 | 1.4794e−5 |
| 1/8 | 0 | 1.6602e−8 | 1.6493e−13 | 0 | 0 |

Symmetric averaging cancels odd polynomial terms. The two-speed formula cancels the quadratic term too. A byte transition breaks that argument. At quarter offsets the formula imports a third of the previous error with reversed sign. At full offsets the byte mean was even slightly worse than the forward-only error of 4.9582e−4.

Run `python acquisition/speed.py`. The test checks the independent scalar material outputs, byte codes, crossing times, zero offsets and cubic cancellation. Results below the absolute comparison tolerance of 1e−10 are numerical diagnostics. This single pair cannot set a capture speed for other surfaces or justify extrapolation across abrupt changes.
