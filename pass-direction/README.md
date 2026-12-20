# Does the last pass explain a rise in measured volume?

A forest plot can accumulate damage while the measured relief rises after a pass. One explanation adds a fixed offset whenever the last pass was uphill. We ask whether separating direction this way can reconcile measurements with a single gradually changing surface.

The [plan and four-pass example](Plan.md) state the restrictions. The [solver](offset.py) removes the unknown offset by pairing lower and upper restrictions. The [independent check](audit.py) instead finds breakpoints by shifting every interval twice, then constructs a feasible curve at the extremal offsets. Equal slopes need only their highest intercept.

From the repository root, run the synthetic checks with Python and assertions enabled.

```sh
python -B pass-direction/test_offset.py
```

The [tests](test_offset.py) cover 648 combinations of values, clocks, interval widths and shape restrictions. They also check unbounded offset ranges, reversal, translation, the analytic example and rejection of malformed inputs. The [field results](Results.md) show why the fitted offset can change sign. The previous [volume comparison](../traffic/README.md) tested each direction separately and pooled.
