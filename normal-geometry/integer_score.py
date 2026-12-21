"""Replay only after publication of the integer verification protocol."""
from fractions import Fraction as F
from hashlib import sha256
import numpy as np
from angle_box import S
from integer_gap import collect_exact
from integer_grid import enclose
from integer_audit import verify


def assess(low,high):
    assert low <= high
    threshold = F(1,10**12)
    return 'win' if high < -threshold else 'witness' if low > threshold else 'unresolved'


def run():
    from horizon_score import field, filters, load_streams
    ref,area,original = load_streams()
    digest = sha256()
    for values in (ref,area,original):
        assert values.shape == (2,221,3) and np.isfinite(values).all()
        digest.update(np.asarray(values,dtype='<f8').tobytes(order='C'))
    rows = [('triplets',digest.hexdigest())]
    for width in (5,0):
        pairs = [(field(ref,area,s),field(ref,original,s)) for s in filters(width)]
        assert len(pairs)==165
        model = collect_exact(pairs)
        (a,b),maximum,atoms = model
        record = enclose(model)
        lo,hi,index,guard,margin = record
        verify(pairs,model,record)
        rows.append(('model',width,len(atoms),F(a,S),F(b,S),F(maximum,S)))
        rows.append(('grid',width,index,guard,margin))
        rows.append(('maximum',width,lo,hi,assess(lo,hi)))
    return rows


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    for row in run():
        print(*row)
