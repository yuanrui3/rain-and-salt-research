"""Reconstruct the released comparison directly from the original fits.

No use of the pairing scorer, input recorder, change sorter or budget recursion.
"""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from math import fsum, isfinite
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT/'penalties'))
import study as pond


def tables():
    with redirect_stdout(StringIO()):
        design,folds,ref,fine,models = pond.inputs()
        models.update(pond.crossfit(design,folds,ref))
    assert len(design)==164 and len(models)==9
    mat = pond.SURFACE
    frozen = mat.packed(ref)
    gate = mat.smooth((frozen[...,0]/255.-.04)/.90)
    goal = mat.material(frozen[...,2]/255.,gate,'reference')
    result = {}
    for method,q in models.items():
        # Separate each timing choice instead of building a four-cell movie.
        early,late = q[:,:2],q[:,2:]
        a,b = (mat.material(mat.packed(state)[...,2]/255.,gate,'neural')
               for state in (early,late))
        for name,x,y,r in (
                ('ice_order',mat.mm(early),mat.mm(late),mat.mm(ref)),
                ('order_2s',mat.mm(early),mat.mm(late),mat.mm(fine)),
                ('rough_order',a[...,3],b[...,3],goal[...,3]),
                ('normal_order',a[...,:3],b[...,:3],goal[...,:3])):
            left,right = x-r, y-r
            def error(w,d):
                residual = w[:,0]-d[:,1]
                if name=='normal_order':
                    residual = np.hypot.reduce(residual, axis=-1)
                return np.abs(residual).reshape(164,-1).mean(axis=1)
            matched = (error(left,left)+error(right,right))/2
            opposite = (error(left,right)+error(right,left))/2
            result[name,method] = np.array([matched,opposite,(matched+opposite)/2])
    return result


def direction(x):
    return int(x>1e-10)-int(x< -1e-10)


def check(value, printed):
    if not isfinite(value) or not abs(value-float(printed))<=1e-12:
        raise ArithmeticError('reported number')


def validate(report, table):
    lines = report.splitlines()
    assert len(lines)==76 and lines[0]=='storms 164 sites 1 1 16 16'
    seen = set()
    for line in lines[1:]:
        kind,metric,arm,*values = line.split()
        if metric=='metric':
            continue
        key = kind,metric,arm
        assert key not in seen
        seen.add(key)
        if kind=='mean':
            for row,printed in zip(table[metric,arm],values,strict=True):
                check(fsum(row)/164, printed)
            continue
        delta = table[metric,'both']-table[metric,arm]
        averages = [fsum(row)/164 for row in delta]
        if kind=='difference':
            assert len(values)==6
            for v,label,best in zip(averages,values[:3],values[3:],strict=True):
                check(v,label)
                assert best == {-1:'both',0:'tie',1:arm}[direction(v)]
            continue
        assert kind in ('loss','reverse')
        start = direction(averages[0])
        if not start:
            assert values==['no_preference']
            continue
        def crossed(v):
            return direction(v)!=start if kind=='loss' else direction(v)==-start
        # Directly minimize the signed margin at each storm independently.
        bound = fsum(np.minimum(start*delta[0],start*delta[1]))*start/164
        if not crossed(bound):
            assert values==['unreachable']
            continue
        n,value,ids = values
        chosen = set(map(int,ids.split(',')))
        assert len(chosen)==len(ids.split(','))==int(n) and chosen<=set(range(164))
        def switched(which):
            return fsum(delta[int(i in which),i] for i in range(164))/164
        got = switched(chosen)
        check(got,value)
        assert crossed(got)
        # Check every smaller subset for the reported small witnesses.

        assert len(chosen)<=2
        for k in range(len(chosen)):
            assert not any(crossed(switched(c)) for c in combinations(range(164),k))
    expected = {('mean',m,a) for m,a in table}
    expected.update((k,m,c) for m,a in table for c in ('main','scaled','coarse')
                    for k in ('loss','reverse','difference'))
    assert seen==expected


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report = (HERE/'results.txt').read_text('ascii')
    rebuilt = tables()
    validate(report, rebuilt)
    for before,after in (('main both both','both both both'),
                         ('0.00163154515280','0.00163155515280'),
                         (' 153\n',' 152\n'),
                         (' 138,88\n',' 138,138\n'),
                         ('loss ice_order coarse unreachable',
                          'loss ice_order coarse no_preference')):
        assert before in report
        try:
            validate(report.replace(before,after,1),rebuilt)
        except (AssertionError,ArithmeticError):
            continue
        raise AssertionError('altered report accepted')
    print('PASS separate reconstruction, 108 means, 36 decisions and 24 crossing checks')
