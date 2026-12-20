"""Invented scalar and vector cases only. No material or witness inputs."""
import numpy as np
from paired_error import score, verdict


def check(t, p, expected):
    for target, predicted in ((t, p), (t[::-1], p[::-1])):
        result = score(target, predicted)
        np.testing.assert_allclose(result, expected, atol=1e-12, rtol=0)
        h, e, b, d, f = result
        np.testing.assert_allclose([e*e, f*f], [b*b+d*d, b*b+h*h], atol=1e-12, rtol=0)


t = np.array([[[3., 4., 0.]], [[-3., -4., 0.]]])
check(t, t, (5, 0, 0, 0, 5))
check(t, -t, (5, 10, 0, 10, 5))
check(t, t*0, (5, 5, 0, 5, 5))
check(t, t + [0, 0, 6], (5, 6, 6, 0, np.sqrt(61)))
s = np.array([[[4.], [0.]], [[0.], [0.]]])
m = np.repeat(s.mean(axis=0, keepdims=True), 2, axis=0)
check(s, m, (np.sqrt(2), np.sqrt(2), 0, np.sqrt(2), np.sqrt(2)))
check(s, s*0, (np.sqrt(2), 2, np.sqrt(2), np.sqrt(2), 2))
check(m, m, (0, 0, 0, 0, 0))
check(m, s, (0, np.sqrt(2), 0, np.sqrt(2), 0))
assert [verdict(e, 0) for e in (0, 1e-12, 2e-12)] == ["tie", "tie", "loss"]
assert verdict(0, 2e-12) == "win"

for bad in (s[0], s[:1], s[:, :0], t, s * np.nan, np.zeros((2, 2, 2))):
    try:
        score(s, bad)
    except ValueError:
        continue
    raise AssertionError("invalid prediction accepted")
print("Paired RMS controls passed")
