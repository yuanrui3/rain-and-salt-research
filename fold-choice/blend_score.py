"""Use identical fitted states and reference sites for the two mixture oracles."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice
from unittest.mock import patch
from collections import Counter
import numpy as np
from blend import tests,solve
from vector_gap import S,fd,close
from midpoint import residual

ROOT=Path(__file__).parent
NAMES=('ice','rough','normal')


def read():
    expected={}
    rows=(ROOT/'midpoint.txt').read_text().splitlines()
    for row in rows[2:67]:
        s,k,*r=row.split()
        for i,arm in enumerate(fd.base.ARMS):
            expected[int(s),int(k),arm,'ice']=[float(r[j+i]) for j in (9,5)]
    rows=(ROOT/'vector-gap.txt').read_text().splitlines()
    for row in rows[3:263]:
        s,k,arm,name,e,m,*_=row.split()
        expected[int(s),int(k),arm,name]=[float(e),float(m)]
    assert len(expected)==390
    return expected


def evaluate():
    with redirect_stdout(StringIO()):
        x,fold,ref,_,controls=fd.study.inputs()
    packed=S.packed(ref)
    gate=S.smooth((packed[...,0]/255.-.04)/.90)
    target=fd.study.material(packed[...,2],gate,'reference')
    def channels(q):
        ice=residual(q,ref)
        yield ice[:,0:1],ice[:,1:2]
        pred=S.material(S.packed(q)[...,2]/255.,np.tile(gate,(1,2)),'neural')
        e=pred.reshape(164,2,2,16,4)-target[:,None]
        contrast=e[:,:,0]-e[:,:,1]
        for cols,d in [(slice(3,4),1),(slice(0,3),3)]:
            yield tuple(contrast[:,k,:,cols].reshape(164*16,d) for k in (0,1))
    coarse=[solve(a,b)[0] for a,b in channels(controls['coarse'])]
    weather=(fd.base.P/'weather.txt').read_text().splitlines()
    row,=[r.split() for r in weather if r.startswith('errors coarse average ')]
    close(coarse,[float(row[j]) for j in (6,8,10)])
    archive=read()
    out={}
    for k,labels,_ in islice(fd.score.assignments(),4):
        if k==0:
            np.testing.assert_array_equal(labels,fold)
        for seed in range(18023+(k!=0),18040):
            with patch.object(fd.study,'features',lambda x,t:fd.features(x,t,seed)):
                q=fd.score.fit(x,ref,labels)
            for arm,state in zip(fd.base.ARMS,q,strict=True):
                for name,(a,b),c in zip(NAMES,channels(state),coarse,strict=True):
                    key=seed,k,arm,name
                    vals=solve(a,b)
                    close(vals[:2],archive[key])
                    classify=lambda v:fd.base.sign(v-c)
                    assert classify(vals[2])==classify(vals[3])
                    signs=classify(vals[2])+classify(vals[4])
                    assert signs in ('LL','TL','TT','HL','HT','HH')
                    out[key]=(*vals,c,signs)
    assert out.keys()==archive.keys()
    return out


def report(out):
    print('seed partition arm channel full midpoint common dual local a coarse common_local')
    for key in sorted(out):
        *values,signs=out[key]
        print(*key,*(f'{v:.16f}' for v in values),signs)
    codes='LL TL TT HL HT HH'.split()
    print('arm channel',*codes)
    for arm in fd.base.ARMS:
        for name in NAMES:
            counts=Counter(v[-1] for (s,k,a,n),v in out.items() if s!=18023 and (a,n)==(arm,name))
            assert sum(counts.values())==64
            print(arm,name,*(counts[c] for c in codes))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
    report(evaluate())
