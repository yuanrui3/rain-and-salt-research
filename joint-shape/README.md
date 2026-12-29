# One correction for every direction

Suppose one angular comparison needs the middle reading to rise while another needs it to fall. Each comparison may pass on its own even when a single material cannot make both corrections. The [plan](Plan.md) states a joint test with a short proof and a five-reading example.

The [five-node family](JointFamily.md) gives an exact interval of synthetic examples where the two decisions differ at 1%. No measured decision changed at that threshold.

Run the synthetic checks from the repository root with assertions enabled.

```sh
python -B joint-shape/test_joint_family.py
python -B joint-shape/test_joint.py
```

The [optimizer](solver.py) minimizes the largest fractional change across the readings. It returns both corrected readings and signed weights certifying a lower bound. The [independent checker](check.py) tests every subset and verifies that the lower bound equals the achieved error. It also repeats both checks with 80-digit arithmetic. No external solver or measurements are required for the [synthetic tests](test_joint.py).

In the example, allowing 1/11 of each reading (about 9.09%) suffices for each inequality separately, but a single correction requires 10%. This is a mathematical example. The [measured follow-up](Results.md) found six positive gaps across 30 complete sweeps. A feasible correction would only demonstrate consistency with these grid constraints. It would still leave the question of a material fit open.
