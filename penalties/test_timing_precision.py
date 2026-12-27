"""Contrast average and endpoint requirements and verify both published tables."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
import timing_precision as t


def controls():
    left = np.array([[True],[False]])
    right = left[::-1]
    assert left.sum()==right.sum()==1 and not t.intersection([left,right]).any()
    x = np.array([1.,0.,3.,0.]).reshape(1,4,1,1)
    y = np.array([2.,0.,2.,0.]).reshape(x.shape)
    a,b = (t.s.scores(x,target) for target in (np.zeros_like(x),y))
    assert a[0,0]==b[0,0]==2 and a[0,3]!=b[0,3]
    assert np.array_equal(t.s.direction(a,t.s.scores(y,np.zeros_like(x))),
                          [[1,1,-1,0]])


def verify():
    controls()
    stream = StringIO()
    with redirect_stdout(stream):
        t.report()
    lines = stream.getvalue().splitlines()
    paper = Path(__file__).with_name('TimingPrecision.md').read_text().splitlines()
    assert len(lines)==22
    def row(cells):
        assert paper.count('| '+' | '.join(cells)+' |')==1
    for i,(p,q) in enumerate(t.PAIRS):
        names = [p.title(),q.title()]
        for j,c in enumerate(t.s.ident.CONFIGS):
            cells = lines[5*i+j].split()
            assert cells[:4]==[p,q,*c]
            row(names+cells[4:])
        cells = lines[5*i+4].split()
        assert cells[:3]==['counts',p,q]
        row(names+cells[3:])
    for line,tag,title in zip(lines[-2:],['matched','all'],
                              ['Both matched precision choices','All four choices'],strict=True):
        name,*vals = line.split()
        assert name==tag and vals[1:]==['0']*3
        row([title,'Intersection',*vals])
    print(stream.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
