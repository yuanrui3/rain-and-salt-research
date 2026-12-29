"""Project by rays and clip individual unit cells, independent of strip formula."""
from fractions import Fraction as F
from pathlib import Path
from parallax import metrics, OFFSETS, LIMIT, CROSS

HALF = F(1, 2)


def point(u, z):
    return (u - 12)*z/1000


def project(x, z, d):
    return 12 + 500*d + 1000*(x-d)/z


def measure(d, obstacle=True):
    # Intersect a ray with world-space x intervals at each of two depths.
    def ray(u, z):
        return d + (u - 12 - 500*d)*z/1000
    left, right = point(9, 1), point(F(93, 8), 1)
    edge = project(right, 1, d)
    kept = {}
    weight = a = b = F(0)
    for col in range(24):
        for row in range(42):
            x = ray(col + HALF, 2)
            y = (row + HALF - 21)*2/1000
            if not (point(10, 2) <= x < point(14, 2) and -F(1, 500) <= y < F(1, 500)):
                continue
            estimates = (F(7, 8) if point(11, 2) <= x < 0 else HALF,
                         F(5, 8) if x >= 0 else HALF)
            losses = tuple(abs(v - HALF) for v in estimates)
            if not obstacle or not left <= ray(col + HALF, 1) < right:
                kept[col, row] = losses
            # All material boundaries are integral in this raster. Only the
            # blocker can cut a target cell. Each row has unit height.
            blocked = max(0, min(edge, col+1) - max(col, project(left, 1, d)))
            exposed = 1 - blocked if obstacle else 1
            weight += exposed
            a += exposed*losses[0]
            b += exposed*losses[1]
    return (edge, len(kept), *averages(kept), weight, a/weight, b/weight), kept


def averages(rows):
    return tuple(sum(x)/len(rows) for x in zip(*rows.values()))


def main():
    assert __debug__
    assert OFFSETS == tuple(F(n, 8000) for n in range(5))
    assert CROSS == F(1, 4000)
    doc = Path(__file__).with_name('Parallax.md').read_text()
    common = None
    for d in OFFSETS:
        row, kept = measure(d)
        assert row == metrics(d)
        if d in (0, CROSS, LIMIT):
            label = f'{float(1000*d):g} mm'
            assert '| ' + ' | '.join(map(str, (label, *row[1:4], *row[5:]))) + ' |' in doc
        common = kept if common is None else {p:common[p] for p in common if p in kept}
        assert (row[2] > row[3]) == (d >= CROSS)
        assert row[5] < row[6]
        clear, _ = measure(d, False)
        assert clear[1:] == (8, F(3, 32), F(1, 16), 8, F(3, 32), F(1, 16))
        for u in (9, F(93, 8), 12, 14):
            assert project(point(u, 2), 2, d) == u
            assert project(point(u, 1), 1, d) - u == -500*d
    assert len(common) == 4 and averages(common) == (0, F(1, 8))
    assert metrics(F(0))[5:] == (F(9, 152), F(2, 19))
    assert metrics(LIMIT)[5:] == (F(5, 56), F(2, 21))
    assert metrics(CROSS)[2:4] == (F(1, 8), F(1, 12))
    # With an independent 1 m anchor and 1/16 pixel tolerance around
    # the unshifted observation, every admissible offset is below the switch.
    assert F(1, 16)/500 < CROSS
    assert (Path(__file__).with_name('ParallaxPlan.md')).is_file()
    print('PASS projected rays, clipped cells, shared centres and two depths')


if __name__ == '__main__':
    main()
