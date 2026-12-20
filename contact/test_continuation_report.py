"""Require the independent checks to catch sign, clipping and decision errors."""
from fractions import Fraction as Q
from unittest.mock import patch
import verify_continuation as check
from continue_surface import field, depth, affine
from enclose import box


def reject(f):
    try:
        f()
    except AssertionError:
        return
    raise AssertionError('missed a deliberate error')


def run():
    def reversed_response(*args):
        return tuple(-v for v in field(*args))

    def no_clip(x,y,s,event,a,b):
        assert a == b
        c,m = affine(x,y,s,event)
        return box(c+m*a),box(m)

    check.checked.cache_clear()
    with patch.object(check.model,'field',reversed_response):
        reject(lambda:check.checked('Dry',Q(0)))
    with patch.object(check.model,'depth',no_clip):
        reject(lambda:check.checked('Left',Q(1)))
    check.checked.cache_clear()
    row = (check.HERE/'continuation.txt').read_text().splitlines()[0].split()
    spans = [(Q(3,4),Q(1))]
    check.audit_row(row,spans,set())
    for idx,new in ((4,'no'),(5,'?'),(14,'within')):
        broken = row.copy()
        broken[idx] = new
        reject(lambda:check.audit_row(broken,spans,set()))
    print('PASS reversed signed map, missing floor and three decision mutations')


if __name__ == '__main__':
    run()
