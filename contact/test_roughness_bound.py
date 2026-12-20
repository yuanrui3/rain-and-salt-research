"""Check the material-specific inequality separately from paired scoring."""
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path

import numpy as np
import compare
import reference as ref

HERE = Path(__file__).resolve().parent


def check():
    lower = Q(42, 100) - Q(16, 100)*(Q(68, 100)+Q(22, 100))
    assert lower == Q(276, 1000)
    previous = None
    for i in range(257):
        z = i/256
        scalar = np.array([ref.surface(x, y, z)[3] for x, y in ref.POINTS])
        vector = compare.f.evaluate(compare.f.UV, z, 100, float(z > 0), mode="reference")
        compare.close(vector[:, 3], scalar)
        assert scalar.min() >= .09 and scalar.max() <= .654
        if previous is not None:
            assert (scalar-previous).min() >= float(lower)/256-1e-12
        previous = scalar
    rows = [s.split() for s in (HERE/"zones.txt").read_text().splitlines()]
    bound, = [r for r in rows if r[:3] == ["bound", "both_sums", "continuous"]]
    assert bound[-1] == "attained" and Q(bound[-4]) == Q(73, 18122)
    floor = float(lower/2)*sqrt(float(Q(bound[-4])))
    note = (HERE/"RoughnessBound.md").read_text()
    assert "0.138 √(73/18122)" in note and f"{floor:.8f}" in note
    print("Verified 56,576 roughness increments and the physical bound conversion")


if __name__ == "__main__":
    check()
