"""Independent scalar check of tabulated RMS using a three-lamp ring."""
from fractions import Fraction
from math import cos, sin, tau, sqrt, hypot, fsum
from pathlib import Path
import offset_material_score

# Three equally spaced azimuths integrate all quadratic terms. The single
# latitude matches the cap's vertical second moment, not its first moment.
z = sqrt((1.5 + sqrt(.5))/3)
r = sqrt(1-z*z)
ring = [(r*cos(tau*i/3), r*sin(tau*i/3), z) for i in range(3)]


def decode(v):
    raw = [2*int((1+Fraction(float(x)))*255/2+Fraction(1,2))-255 for x in v]
    return tuple(x/hypot(*raw) for x in raw)


def response(branches,light):
    values = [max(0.,fsum(x*y for x,y in zip(n,light,strict=True))) for n in branches]
    return fsum([values[0],-values[1],-values[2],values[3]])


def measure(fields,inside):
    bound = 1.
    samples = []
    for i,keep in enumerate(inside):
        vectors = [tuple(fields[k,j,i,:3]) for k in range(2) for j in range(2)]
        decoded = list(map(decode,vectors))
        for x,y,h in vectors+decoded:
            bound = min(bound,(h-hypot(x,y))*sqrt(.5))
        if keep:
            for lamp in ring:
                d = response(vectors,lamp)
                q = response(decoded,lamp)
                samples.append((d,q,q-d))
    assert bound>1e-12 and len(samples)==219
    a,b,e = [sqrt(fsum(x*x for x in column)/219) for column in zip(*samples)]
    return bound,a,b,e,e-a


def main():
    rows = {}
    def observe(order,name,depths,fields,other,inside,emerged):
        for label,source in [('Primary',fields),('Independent',other)]:
            rows[label,order,name] = measure(source,inside)
    offset_material_score.collect(observe)
    assert len(rows)==12
    for line in Path(__file__).with_name('OffsetLightResults.md').read_text().splitlines():
        if line.startswith(('| Primary |','| Independent |')):
            cells = [x.strip() for x in line.split('|')[1:-1]]
            expected = rows.pop(tuple(cells[:3]))
            for x,y in zip(expected,cells[3:8],strict=True):
                assert abs(x-float(y))<5.01e-13
            assert cells[8]==('yes' if expected[-1]>1e-12 else 'no')
    assert not rows
    print('Three-lamp ring matches all twelve diffuse comparisons.')


if __name__=='__main__':
    main()
