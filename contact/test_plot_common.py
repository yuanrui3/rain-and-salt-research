"""Check all 663 plotted positions against an independent event replay."""
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from compare import f

ROOT = Path(__file__).resolve().parent
NS = "{http://www.w3.org/2000/svg}"


def expected():
    start = np.array([f.replay(False, branch, 8, 8)[0] for branch in (False, True)])
    upper = f.Y >= 0
    def fields(left, right):
        loss = upper * np.where(f.X > 0, right/256, left/256)
        off, on = start-loss
        def rough(z):
            return f.evaluate(f.UV, z, 100, z > 0, mode="reference")[:, 3]
        return np.stack((off, on-off, rough(on)-rough(off)))
    changes = fields(8, 0)-fields(0, 9)
    assert not (changes[1] != 0).any()
    assert (changes[2] < -1e-12).sum() == 24
    assert (changes[2] > 1e-12).sum() == 19
    cells = {}
    for centre, values in zip((214, 600, 986), changes, strict=True):
        for x, y, value in zip(f.X, f.Y, values, strict=True):
            colour = "#08796c" if value > 1e-12 else "#ae4b24" if value < -1e-12 else "#d9e2e3"
            cells[centre+18*x, 273-18*y] = colour
    return cells


def check(svg, cells):
    points = {}
    for rect in ET.fromstring(svg).iter(NS+"rect"):
        if rect.get("width") == "16":
            assert rect.get("height") == "16"
            pos = int(rect.get("x"))+8, int(rect.get("y"))+8
            assert pos not in points
            points[pos] = rect.get("fill")
    assert len(points) == 663 and points == cells


if __name__ == "__main__":
    data = (ROOT/"common.svg").read_text()
    pixels = expected()
    check(data, pixels)
    for change in ('width="16"', 'fill="#08796c"', 'fill="#d9e2e3"', 'fill="#ae4b24"'):
        try:
            check(data.replace(change, 'width="15"' if change.startswith("width") else 'fill="#000"', 1),
                  pixels)
        except AssertionError:
            continue
        raise AssertionError("corrupted map passed")
    print("All 663 positions match vector replay and four altered maps were rejected")
