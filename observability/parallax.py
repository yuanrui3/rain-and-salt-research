"""Exact comparison of centre sampling and visible-area integration."""
from fractions import Fraction as F

LIMIT = F(1, 2000)
CROSS = LIMIT / 2
OFFSETS = (F(0), CROSS / 2, CROSS, (CROSS + LIMIT) / 2, LIMIT)


def metrics(d):
    if not isinstance(d, F) or not 0 <= d <= LIMIT:
        raise ValueError('expected exact offset in metres')
    # A point at Z has horizontal shift 500*d - 1000*d/Z.
    edge = F(93, 8) - 500*d
    strip = 12 - edge
    # A ray on the right edge misses the half-open occluder.
    boundary = int(edge <= F(23, 2))
    centres = 2 + boundary
    width = 2 + strip
    return (edge, 2*centres, F(3*boundary, 8*centres), F(1, 4*centres),
            2*width, F(3, 8)*strip/width, F(1, 4)/width)


def main():
    print('offset_mm edge_px centres A_abs B_abs area_px2 A_area_abs B_area_abs')
    for d in OFFSETS:
        print(1000*d, *metrics(d))


if __name__ == '__main__':
    main()
