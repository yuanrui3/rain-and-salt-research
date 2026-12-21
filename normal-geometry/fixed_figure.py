"""Plot the fitted lamp signs in slope coordinates, with an independent matrix check."""
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

from fixed_audit import audit
from fixed_disk import value
from fixed_matrix import MARGIN


def positive(matrix):
    a, b, c, d, e, f = matrix
    # Subtract an error allowance on all three axes, then test leading minors.
    a, c, f = a-MARGIN, c-MARGIN, f-MARGIN
    return a > 0 and a*c > b*b and a*c*f+2*b*d*e-a*e*e-c*d*d-f*b*b > 0


def ellipse(m):
    # q = peak - A (x-x0 + B/A (y-y0))² - (C-B²/A)(y-y0)².
    a, b, c, d, e, _ = m
    a, b, c = -a, -b, -c
    det = a*c-b*b
    assert a > 0 and det > 0
    x, y = (c*d-b*e)/det, (a*e-b*d)/det
    peak = value(m, (x, y))
    assert peak > 0
    dx, dy = sqrt(peak/a), sqrt(peak*a/det)
    shear = -float(b/a)*dy
    center = float(x), float(y)
    # Check the drawing transform against the quadratic, without using
    # the rendered geometry for any sign conclusion.
    for u, v in [(1, 0), (0, 1), (-.6, .8), (.8, -.6)]:
        pt = center[0]+u*dx+v*shear, center[1]+v*dy
        assert abs(value(m, pt)) < 1e-12*float(peak)
    return *center, dx, shear, dy


def panels(lines):
    assert audit(lines) == 4
    fields = [tuple(map(F, line.split()[2:])) for line in lines if line.startswith('matrix ')]
    assert len(fields) == 8
    assert all(positive(m) for m in fields[:6])
    for m in fields[6:]:
        assert value(m, (0, 0)) > MARGIN and value(m, (-1, 0)) < -MARGIN
        ellipse(m)
    return ellipse(fields[6])


def draw(lines):
    x, y, dx, shear, dy = panels(lines)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="455" '
           'viewBox="0 0 1040 455" role="img" aria-labelledby="title desc">',
           '<title id="title">Changing the direction of a high lamp</title>',
           '<desc id="desc">The higher weight produces greater drift for all directions in '
           'three comparisons. For continuous frost without pair 30 it produces greater '
           'drift near vertical and less at the left rim.</desc>',
           '<rect width="1040" height="455" fill="white"/>']
    ink, red, blue = '#193449', '#d37843', '#20788b'

    def label(x, y, text, size=16, center=False, bold=False):
        out.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" '
                   f'text-anchor="{"middle" if center else "start"}" fill="{ink}" '
                   f'font-weight="{700 if bold else 400}">{text}</text>')

    def dot(x, y):
        out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{ink}" stroke="white" stroke-width="1.5"/>')

    label(25, 37, 'Does the higher training weight make the response steadier?', 25, bold=True)
    label(25, 66, 'Each disk covers lamp directions up to 45° from vertical. The center is overhead. Dots mark checked directions.')
    for left, color, legend in [(25, red, 'More drift'), (178, blue, 'Less drift')]:
        out.append(f'<rect x="{left}" y="87" width="17" height="17" fill="{color}"/>')
        label(left+26, 101, legend)
    for i, (kind, subset) in enumerate([('Eight-bit', 'All pairs'), ('Eight-bit', 'Omit 30'),
                                        ('Continuous', 'All pairs'), ('Continuous', 'Omit 30')]):
        center, r = 142+252*i, 98
        label(center, 143, kind+' · '+subset, 17, True, True)
        out.append(f'<circle cx="{center}" cy="265" r="{r}" fill="{blue if i == 3 else red}"/>')
        if i == 3:
            out.append(f'<circle cx="0" cy="0" r="1" fill="{red}" transform="matrix('
                       f'{r*dx:.6f} 0 {r*shear:.6f} {-r*dy:.6f} {center+r*x:.6f} {265-r*y:.6f})"/>')
            dot(center-r, 265)
        dot(center, 265)
    label(25, 405, 'The last disk shows the approximate zero boundary of the first reconstruction. Colors show sign alone.')
    label(25, 431, 'Positions are horizontal lamp components divided by the vertical component. Area does not represent probability.', 15)
    return '\n'.join(out+['</svg>'])


if __name__ == '__main__':
    print(draw(Path(__file__).with_name('fixed.txt').read_text().splitlines()))
