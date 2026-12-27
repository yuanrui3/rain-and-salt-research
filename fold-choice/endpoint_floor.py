"""Independent coefficients for every endpoint, site and material channel."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice
from pathlib import Path
from unittest.mock import patch
import numpy as np
from vector_gap import S,fd,close
from endpoint_arc import tests,project,scalar,length

NAMES=['rough','chord','arc']
ORDERS=['wet','dry','joint']


def average(a):
    assert a.shape==(164,2,16)
    return np.r_[a.mean((0,2)),a.mean()]


def evaluate():
    with redirect_stdout(StringIO()):
        x,fold,ref,_,controls=fd.study.inputs()
    packed=S.packed(ref)
    gate=S.smooth((packed[...,0]/255.-.04)/.90)
    t=fd.study.material(packed[...,2],gate,'reference')
    archive=Path(__file__).with_name('blend-endpoint.txt').read_text().splitlines()
    earlier={(r[0],r[1]):np.array(r[2:5],float) for r in map(str.split,archive[2:10])}
    def render(q):
        raw=fd.study.material(S.packed(q)[...,2],np.tile(gate,(1,2)),'neural')
        return raw[:,:2],raw[:,2:]
    def baseline(u,v,name):
        a=average((abs(u[...,3]-t[...,3])+abs(v[...,3]-t[...,3]))/2)
        b=average((length(u[...,:3]-t[...,:3])+length(v[...,:3]-t[...,:3]))/2)
        close(a,earlier[name,'rough'])
        close(b,earlier[name,'normal'])
        return np.stack([a,b,b])
    coarse=baseline(*render(controls['coarse']),'coarse')
    out={}
    for k,labels,_ in islice(fd.score.assignments(),4):
        if k==0:
            np.testing.assert_array_equal(labels,fold)
        for s in range(18023+int(k!=0),18040):
            with patch.object(fd.study,'features',lambda x,tr:fd.features(x,tr,s)):
                pair=fd.score.fit(x,ref,labels)
            for arm,state in zip(fd.base.ARMS,pair,strict=True):
                u,v=render(state)
                if (s,k,arm)==(18027,0,'main'):
                    baseline(u,v,'fitted')
                rough=scalar(u[...,3],v[...,3],t[...,3])
                chord,arc=project(u[...,:3],v[...,:3],t[...,:3])
                out[s,k,arm]=np.stack([average(a) for a in [rough,chord,arc]])
    assert len(out)==130
    return coarse,out


def main():
    tests()
    coarse,out=evaluate()
    print('seed partition arm channel wet dry joint')
    def show(s,k,arm,arr):
        for name,v in zip(NAMES,arr,strict=True):
            print(s,k,arm,name,*(f'{x:.15f}' for x in v))
    show('-','-','coarse',coarse)
    for key in sorted(out):
        show(*key,out[key])
    print('arm channel order lower tied higher')
    for arm in fd.base.ARMS:
        delta=np.array([v-coarse for (s,k,a),v in out.items() if a==arm and s!=18023])
        assert delta.shape==(64,3,3)
        for j,name in enumerate(NAMES):
            for i,order in enumerate(ORDERS):
                signs=list(map(fd.base.sign,delta[:,j,i]))
                print(arm,name,order,*(signs.count(v) for v in 'LTH'))
        for j in (1,2):
            print(arm,NAMES[j],'joint_failure',np.sum(~np.all(delta[:,[0,j],:2]<-1e-9,axis=(1,2))))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
