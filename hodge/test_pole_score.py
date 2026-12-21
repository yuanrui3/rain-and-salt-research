"""Construct known reversal, tie and improvement cases before scoring maps."""
from math import sin,sqrt
from collections import Counter
import numpy as np
from test_visit_example import surface
from pole_score import evaluate
from pole_verify import verify


def pair(t,swap):
    a,b = 7/16,3/128
    z = surface(0,0)
    def same(x):
        return np.stack((x,x))
    target = np.stack((z,surface(0,t)))
    return {2:same(surface(a,0)),3:same(surface(a,b)),7:same(surface(-a,b)),
            8:target[::-1] if swap else target,14:same(z)}


def check(rows,source):
    archive = iter(rows)
    verify('analytic',source,archive)
    assert next(archive,None) is None


def run():
    b = 3/128
    for swap in (False,True):
        for t in (b/4,b/2,b):
            source = pair(t,swap)
            rows = list(evaluate('analytic',source))
            check(rows,source)
            assert Counter(row.split()[0] for row in rows)==dict(
                bytes=8,cell=32,part=128,primary=1)
            reversal = t<b/2
            assert ('primary reversal' if reversal else 'primary absent') in rows
            cell, = (row.split() for row in rows if row.startswith('cell analytic Commit Early 8 '))
            assert cell[-3:]==(['1','1','209'] if reversal else ['1','0','-1'])
            np.testing.assert_allclose(list(map(float,cell[7:9])),
                np.array([2*sin(t/2),2*sin((b-t)/2)])/sqrt(221),rtol=0,atol=1e-15)
            group = 'stamp' if swap else 'omission'
            part, = (row.split() for row in rows if row.startswith(
                'part analytic Commit Early 8 '+group+' '))
            counts = [int(t>b/2),int(t==b/2),int(reversal)]
            assert list(map(int,part[6:11]))==[1,*counts,int(reversal)]
    for start,index,value in [('bytes',5,'957'),('part',6,'999'),
                              ('part',11,'0.3'),('cell',6,'0.01'),
                              ('cell',11,'27'),('primary',1,'reversal')]:
        corrupt = rows.copy()
        j = next(i for i,s in enumerate(rows) if s.startswith(start+' '))
        line = corrupt[j].split()
        assert line[index]!=value
        line[index] = value
        corrupt[j] = ' '.join(line)
        try:
            check(corrupt,source)
        except AssertionError:
            continue
        raise AssertionError('undetected edit')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS measured chord formulas on six synthetic cases and six rejected edits')
