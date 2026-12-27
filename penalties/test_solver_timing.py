"""Verify the fixed solver comparison and its tables."""
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
import numpy as np
import solver_timing as s


def verify():
    a = np.array([[[0.,0.,3.,1.5],[3.,3.,3.,3.],[3.,3.,3.,3.]]])
    b = np.full_like(a,2.)
    assert not s.direction(a,a).any()
    assert np.array_equal(s.direction(a,b),-s.direction(b,a))
    assert s.flags(s.direction(a,b)).tolist()==[[True,False,True,False]]
    out = StringIO()
    with redirect_stdout(out):
        s.report()
    paper = Path(__file__).with_name('SolverTiming.md').read_text().splitlines()
    lines = out.getvalue().splitlines()
    assert len(lines)==15
    names = ['Higher vs lower','Higher vs solver','Lower vs solver']
    for i,(pair,name) in enumerate(zip(s.ARMS,names,strict=True)):
        a,b,scope,*totals = lines[12+i].split()
        assert (a,b)==pair and scope=='all'
        assert paper.count('| '+' | '.join([name,*totals])+' |')==1
        for j,config in enumerate(s.ident.CONFIGS):
            row = lines[3*j+i].split()
            assert row[:4]==[*pair,*config] and row[7:]==totals
            assert paper.count('| '+' | '.join([name,config[0].title(),*row[4:7]])+' |')==1
            if i:
                assert row[4]=='HHH' and row[6][-1]=='L'
    print(out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
