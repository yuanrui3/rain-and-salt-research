"""Axial replay checks on constructed fields, including an exact tie."""
from tilt_score import run, polygon_gap
from horizon_check import AXES


def check():
    z = (0.,0.,1.)
    b = ([(i*.60, j*.48, .64) for j in (1,-1) for i in (1,-1)], [1,-1,-1,1])
    zero = ([z], [0])
    for x,y,tag in ((b,zero,'witness'),(zero,b,'win'),(b,b,'unresolved')):
        pairs = [(x,y)]*3
        axes = {k:polygon_gap(pairs,h)
                for k,h in zip(('+x','-x','+y','-y','+z'),AXES[:5],strict=True)}
        rows = list(run(pairs,axes))
        assert len(rows)==1 and rows[0][-1]==tag
        axes['+x'] += 1e-10
        try:
            list(run(pairs,axes))
        except ArithmeticError:
            continue
        raise AssertionError('axial corruption ignored')
    thin = ([(1e-12,0.,1.),z], [1,-1])
    assert abs(polygon_gap([(thin,zero)],z)) < 1e-20
    print('PASS synthetic gap, near-coincident polygon and archive rejection')


if __name__ == '__main__':
    check()
