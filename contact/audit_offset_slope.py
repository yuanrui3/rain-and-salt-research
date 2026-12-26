"""Audit reported RMS values without the packed implementation."""
from decimal import Decimal, localcontext, ROUND_HALF_UP
from math import fsum, hypot, sqrt
from pathlib import Path
from audit_offset_light import ring, response
import offset_material_score


def reconstruct(v,bits):
    scale = 4*(2**(bits-1)-1)
    x,y,z = (Decimal.from_float(float(t)) for t in v)
    with localcontext() as context:
        context.prec = 100
        a,b = (int((w*scale/z).to_integral_value(rounding=ROUND_HALF_UP)) for w in (x,y))
    length = hypot(a,b,scale)
    return (a/length,b/length,scale/length)


def check(fields,mask,bits):
    samples = []
    for i in mask.nonzero()[0]:
        source = [fields[a,b,i,:3] for a in (0,1) for b in (0,1)]
        stored = [reconstruct(v,bits) for v in source]
        for lamp in ring:
            d,q = response(source,lamp),response(stored,lamp)
            samples.append((d,q,q-d))
    assert len(samples)==219
    return tuple(sqrt(fsum(t*t for t in col)/219) for col in zip(*samples))


def main():
    expected = {}
    def observe(order,name,z,fields,other,inside,emerged):
        for label,source in [('Primary',fields),('Independent',other)]:
            for bits in (8,11,12):
                expected[label,order,name,bits] = check(source,inside,bits)
    offset_material_score.collect(observe)
    assert len(expected)==36
    for line in Path(__file__).with_name('OffsetSlopeResults.md').read_text().splitlines():
        if line.startswith('## '):
            ev = line.split()[1]
        if line.startswith(('| stamp first |','| wash first |')):
            cells = [x.strip() for x in line.split('|')[1:-1]]
            values = expected.pop((ev,cells[0],cells[1],int(cells[2])))
            for value,entry in zip(values,cells[4:7],strict=True):
                assert abs(value-float(entry))<5.01e-13
            assert cells[-1]==('yes' if values[0]-values[2]>1e-12 else 'no')
    assert not expected
    print('Independent decimal rounding and ring quadrature reproduced 36 RMS triplets.')


if __name__=='__main__':
    main()
