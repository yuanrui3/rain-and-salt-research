"""Did the baseline have any freedom to mix the same two outputs?"""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import math
import numpy as np
from vector_gap import fd,S,close

ROOT=Path(__file__).parent


def read(name):
    return [s.split() for s in (ROOT/name).read_text().splitlines()]


def inputs():
    with redirect_stdout(StringIO()):
        _,_,ref,_,states=fd.study.inputs()
    q=states['coarse']
    thickness=S.mm(q)
    raw=.85*q[...,1]*S.smooth(thickness/1.6)
    packed=S.packed(q)[...,2]
    for i,j in np.ndindex(packed.shape):
        heat,rime=map(float,q[i,j])
        depth=max(-heat,0.)
        u=min(1.,depth/1.6)
        value=.85*rime*u*u*(3-2*u)
        assert abs(depth-thickness[i,j])<1e-13 and abs(value-raw[i,j])<1e-13
        assert math.floor(255*value+.5)==packed[i,j]
    truth=S.packed(ref)
    gate=S.smooth((truth[...,0]/255.-.04)/.90)
    target=fd.study.material(truth[...,2],gate,'reference')
    mat=fd.study.material(packed,np.tile(gate,(1,2)),'neural')
    for j in range(4):
        close(mat[:,j],fd.study.material(packed[:,j],gate[:,j%2],'neural'))
    assert mat.shape==(164,4,16,4)
    return thickness,raw,packed,gate,mat,target


def norm(x):
    return np.linalg.norm(x,axis=-1)


def score(p,t):
    wet,dry=p[:,0]-t[:,0],p[:,1]-t[:,1]
    r=[wet,dry,wet-dry]
    return np.array([abs(v[...,3]).mean() for v in r]+[norm(v[...,:3]).mean() for v in r])


def decisions(scores):
    limits=scores-1e-9
    print('byte_min_slack',f'{min(limits-np.array(read("storm-witness.txt")[2][1:7],float)):.16f}')
    for row in read('storm-score.txt')[1:]:
        key=' '.join(row[:3])
        if row[-1]=='excluded':
            print(key,'rough_exclusion',f'{float(row[6]):.16f}')
        elif row[0]=='18027':
            weights=np.array(read('storm-support.txt')[2][1:],float)
            original=read('blend-endpoint.txt')
            coarse=np.array([float(r[i]) for r in original[2:4] for i in (2,3,5)])
            lower=float(read('storm-support.txt')[1][1])+weights @ (coarse-scores)
            print(key,'weighted_exclusion',f'{lower:.16f}')
        else:
            value=np.array(read('storm-witness.txt')[1][1:7],float)
            print(key,'pass_slack',f'{min(limits-value):.16f}')


def main():
    thickness,raw,code,gate,mat,t=inputs()
    print('order field count total max_abs_or_norm')
    a,b=mat[:,:2],mat[:,2:]
    for j,label in enumerate(['wet','dry']):
        for name,x in [('thickness',thickness),('raw',raw),('byte',code),
                       ('rough',mat[...,3]),('normal',mat[...,:3])]:
            u,v=x[:,j].astype(float),x[:,j+2].astype(float)
            delta=norm(u-v) if name=='normal' else abs(u-v)
            unequal=np.any(u!=v,axis=-1) if name=='normal' else u!=v
            print(label,name,unequal.sum(),delta.size,f'{delta.max():.17g}')
        print(label,'changed_byte_open',np.sum((code[:,j]!=code[:,j+2])&(gate[:,j]>0)))
    base=(score(a,t)+score(b,t))/2
    old=read('blend-endpoint.txt')
    close(base,[float(r[i]) for r in old[2:4] for i in (2,3,5)])
    def show(name,s):
        print(name,*(f'{x:.16f}' for x in s))
    show('archived',base)
    if np.array_equal(a,b):
        p=a.copy()
        p[...,:3]/=norm(p[...,:3])[...,None]
        normalized=score(p,t)
        np.testing.assert_array_equal(normalized[:3],base[:3])
        show('renormalized',normalized)
        print('max_length_error',f'{abs(norm(a[...,:3])-1).max():.17g}')
        decisions(normalized)
    else:
        r=abs(a[...,3]-b[...,3]).mean((0,2))
        d=norm(a[...,:3]-b[...,:3])
        err=np.maximum(abs(norm(a[...,:3])-1),abs(norm(b[...,:3])-1))
        n=(d+err+np.maximum(0.,1-norm((a[...,:3]+b[...,:3])/2))).mean((0,2))
        show('maximum_shift',np.r_[r,r.sum(),n,n.sum()])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
