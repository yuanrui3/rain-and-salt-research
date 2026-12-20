"""Apply the verified centroid bounds to the three fixed derived snow ratios."""
from fractions import Fraction as F

from geometry import CAPS, HERE, cone, geometry
from study import CUTS, check_decision, classify, display, loss, readings


def score(brackets, source):
    observed = readings(source)
    lines = ['radius_deg delta lower upper width_index']
    for g in cone.RADII:
        for cap in CAPS:
            l, u, k = brackets[g, cap]
            index = 'diffuse' if k is None else str(k)
            lines.append(f'{g} {cap} {l} {u} {index}')
    lines.append('radius_deg delta sample min_error_pct_low min_error_pct_high at_1pct at_2pct at_5pct')
    for g in cone.RADII:
        for cap in CAPS:
            l, u, _ = brackets[g, cap]
            for name, r in observed.items():
                low = display(loss(r, F(1), u), False)
                high = display(loss(r, F(1), l), True)
                verdicts = []
                for t in CUTS:
                    label = classify(r, F(1), l, u, t)
                    check_decision(r, F(1), l, u, t, label)
                    verdicts.append(label)
                lines.append(' '.join((str(g), str(cap), name, low, high, *verdicts)))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    brackets = geometry()
    path = HERE.parent/'cross-view'/'bounds.txt'
    print(score(brackets, path.read_text(encoding='ascii')), end='')
