"""Replay the fixed schedule table without solving a mixture optimization."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice
from pathlib import Path
from unittest.mock import patch
import math
import numpy as np
from vector_gap import S,fd,close

ROOT=Path(__file__).parent


def inputs():
    with redirect_stdout(StringIO()):
        x,_,ref,_,_=fd.study.inputs()
    _,labels,_=next(islice(fd.score.assignments(),1,None))
    with patch.object(fd.study,'features',lambda x,tr:fd.features(x,tr,18038)):
        q=fd.score.fit(x,ref,labels)[list(fd.base.ARMS).index('both')]
    code=S.packed(ref)
    gate=S.smooth((code[...,0]/255.-.04)/.90)
    target=fd.study.material(code[...,2],gate,'reference')
    pred=[fd.study.material(S.packed(q[:,j])[...,2],gate[:,j%2],'neural') for j in range(4)]
    return pred,target


def replay(p,t,w):
    sums=[[] for _ in range(6)]
    for i,a in enumerate(w):
        for site in range(16):
            errors=[]
            for j in (0,1):
                early,late=p[j][i,site],p[j+2][i,site]
                v=[(1-a)*float(x)+a*float(y) for x,y in zip(early,late,strict=True)]
                size=math.hypot(*v[:3])
                assert size>0
                v[:3]=[x/size for x in v[:3]]
                assert abs(math.hypot(*v[:3])-1)<1e-12
                errors.append([x-float(y) for x,y in zip(v,t[i,j,site],strict=True)])
            errors.append([x-y for x,y in zip(*errors,strict=True)])
            for k,r in enumerate(errors):
                sums[k].append(abs(r[3]))
                sums[k+3].append(math.hypot(*r[:3]))
    assert all(len(v)==164*16 for v in sums)
    return np.array([math.fsum(v)/len(v) for v in sums])


def main():
    records=(ROOT/'storm-weights.txt').read_text().splitlines()
    assert records[0]=='pair binary64 byte'
    original=[]
    rounded=[]
    for j,line in enumerate(records[1:]):
        i,x,y=line.split()
        a=float.fromhex(x)
        assert int(i)==j and 0<=a<=1 and math.floor(255*a+.5)==int(y)
        original.append(a)
        rounded.append(int(y)/255)
    assert len(original)==164
    pred,target=inputs()
    prior=(ROOT/'storm-normals.txt').read_text().splitlines()
    assert prior[5]=='fit 18038 1 both'
    baseline=(ROOT/'blend-endpoint.txt').read_text().splitlines()[2:4]
    coarse=np.array([float(r[i]) for r in map(str.split,baseline) for i in (2,3,5)])
    print('format wet_rough dry_rough contrast_rough wet_normal dry_normal contrast_normal gap above_tie status')
    for key,w in [('original',original),('byte',rounded)]:
        values=replay(pred,target,w)
        if key=='original':
            close(values,np.array(prior[6].split()[1:],float))
        gap=min(coarse-values)
        print(key,*(f'{v:.15f}' for v in [*values,gap,gap-1e-9]),'pass' if gap>1.01e-9 else 'miss')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
