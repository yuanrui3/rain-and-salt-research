"""Independent three-lamp replay of the bilinear RMS and cross terms."""
from decimal import Decimal, localcontext, ROUND_HALF_UP
from pathlib import Path
from math import sqrt, hypot, fsum
from audit_offset_light import response,ring
import offset_material_score


def store(row,fmt):
    x,y,z = (Decimal.from_float(float(t)) for t in row)
    den = z if fmt=='S' else Decimal(1)
    scale = 127 if fmt=='U' else 508
    with localcontext() as context:
        context.prec = 100
        pair = tuple(t/den for t in (x,y))
        stored = tuple(int((t*scale).to_integral_value(rounding=ROUND_HALF_UP))/scale for t in pair)
    return (*map(float,row),*map(float,pair),*stored)


def direction(x,y,z):
    r = hypot(x,y,z)
    return x/r,y/r,z/r


def reconstruct(data,fmt):
    def lift(x,y):
        return direction(x,y,1) if fmt=='S' else (x,y,sqrt(1-x*x-y*y))
    return direction(*data[:3]),lift(*data[3:5]),lift(*data[5:])


def audit(n,fmt):
    vertices = [[store(v,fmt) for v in branch] for branch in n.reshape(4,221,3)]
    terms = []
    for i in range(16):
        for j in range(12):
            start = i*13+j
            for u in (1,3):
                for v in (1,3):
                    corners = [(start+13*a+b,(u if a else 4-u)*(v if b else 4-v))
                               for a in (0,1) for b in (0,1)]
                    directions = []
                    for table in vertices:
                        data = [fsum(table[k][c]*w for k,w in corners)/16 for c in range(7)]
                        directions.append(reconstruct(data,fmt))
                    for lamp in ring:
                        r,p,q = [response(group,lamp) for group in zip(*directions)]
                        terms.append((r*r,(q-r)**2,(p-r)**2,(q-p)**2,2*(p-r)*(q-p)))
    assert len(terms)==2304
    return tuple(sqrt(fsum(col)/2304) if i<4 else fsum(col)/2304
                 for i,col in enumerate(zip(*terms)))


def main():
    expected = {}
    def observe(order,name,z,fields,other,inside,emerged):
        for label,source in [('Primary',fields),('Independent',other)]:
            for fmt in 'SXU':
                expected[label,order,name,fmt] = audit(source[...,:3],fmt)
    offset_material_score.collect(observe)
    assert len(expected)==36
    for line in Path(__file__).with_name('OffsetFilterResults.md').read_text().splitlines():
        if line.startswith('## '):
            label = line.split()[1]
        if line.startswith(('| stamp first |','| wash first |')):
            fields = [s.strip() for s in line.split('|')[1:-1]]
            if len(fields)==9:
                key = (label,)+tuple(fields[:3])
                for x,y in zip(expected.pop(key),fields[3:8],strict=True):
                    assert abs(x-float(y))<5.01e-13
    assert not expected
    print('Decimal rounding and three lamps recovered the 36 filtered error decompositions.')


if __name__=='__main__':
    main()
