"""Compare verified sensitivity bounds with the original three red ratios."""
from fractions import Fraction as F

from geometry import geometry
from paired import BASE, CAPS, cone
from study import CUTS, classify, display, loss, readings


def width(k):
    return 'diffuse' if k is None else str(k)


def measure(brackets,source):
    observed = readings(source)
    lines = ['radius_deg eta L U lower_width_index upper_width_index']
    for (g,eta),(l,u,i,j) in brackets.items():
        lines.append(f'{g} {eta} {l} {u} {width(i)} {width(j)}')
    lines.append('radius_deg eta sample min_error_pct_lower min_error_pct_upper at_1pct at_2pct at_5pct')
    for g in cone.RADII:
        for eta in CAPS:
            l,u,_,_ = brackets[g,eta]
            for name,r in observed.items():
                bounds = display(loss(r,F(1),u),False),display(loss(r,F(1),l),True)
                labels = [classify(r,F(1),l,u,t) for t in CUTS]
                lines.append(' '.join([str(g),str(eta),name,*bounds,*labels]))
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    checked = geometry()
    source = (BASE.parent/'cross-view'/'bounds.txt').read_text(encoding='ascii')
    print(measure(checked,source),end='')
