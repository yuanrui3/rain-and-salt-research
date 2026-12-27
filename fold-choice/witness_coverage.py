"""Fixed mixture weights with independently controlled coverage sources."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice,product
from pathlib import Path
from unittest.mock import patch
import math
import numpy as np
from vector_gap import fd,S,close
from storm_witness import replay
from coarse_blend import score,read

ROOT=Path(__file__).parent


def inputs():
    with redirect_stdout(StringIO()):
        x,_,ref,_,controls=fd.study.inputs()
    _,labels,_=next(islice(fd.score.assignments(),1,None))
    with patch.object(fd.study,'features',lambda x,tr:fd.features(x,tr,18038)):
        fit=fd.score.fit(x,ref,labels)[list(fd.base.ARMS).index('both')]
    raw=read('storm-weights.txt')[1:]
    weights={'original':np.array([float.fromhex(r[1]) for r in raw]),
             'byte':np.array([int(r[2])/255 for r in raw])}
    assert len(raw)==164
    refcode=S.packed(ref)
    tile=np.tile(refcode[...,0],(1,2))
    gate=lambda c:S.smooth((c/255.-.04)/.90)
    target=fd.study.material(refcode[...,2],gate(refcode[...,0]),'reference')
    outputs={}
    for key,q in [('fit',fit),('coarse',controls['coarse'])]:
        packed=S.packed(q)
        c=packed[...,0]
        def smooth(z):
            u=min(1.,max(0.,z))
            return u*u*(3-2*u)
        for i,j in np.ndindex(c.shape):
            h=max(0.,-float(q[i,j,0]))
            assert math.floor(255*smooth(h/1.25)+.5)==c[i,j]
        print('changed',key,int((c!=tile).sum()),int((gate(c)!=gate(tile)).sum()))
        for policy,coverage in [('fixed',tile),('predicted',c)]:
            p=fd.study.material(packed[...,2],gate(coverage),'neural')
            outputs[key,policy]=p
            for j in range(4):
                g=np.array([smooth((float(k)/255-.04)/.90) for k in coverage[:,j]])
                close(p[:,j],S.material(packed[:,j,2]/255.,g,'neural'))
            print('unequal',key,policy,int((p[:,:2]!=p[:,2:]).any(-1).sum()))
    return outputs,target,weights


def mixture(p,w):
    m=p[:,:2]+w[:,None,None,None]*(p[:,2:]-p[:,:2])
    n=m[...,:3]
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    close(np.linalg.norm(n,axis=-1),1)
    return m


def main():
    data,t,weights=inputs()
    base={}
    fitted={}
    prior=read('storm-witness.txt')
    original=read('blend-endpoint.txt')
    def show(row):
        return ' '.join(f'{x:.16f}' for x in row)
    for g in ['fixed','predicted']:
        p=data['coarse',g]
        base[g]=(score(p[:,:2],t)+score(p[:,2:],t))/2
        if g=='fixed':
            close(base[g],np.array([r[i] for r in original[2:4] for i in (2,3,5)],float))
        print('coarse',g,show(base[g]))
        p=data['fit',g]
        for j,(label,w) in enumerate(weights.items(),1):
            s=fitted[label,g]=score(mixture(p,w),t)
            close(s,replay(p.transpose(1,0,2,3),t,w))
            if g=='fixed':
                close(s,np.array(prior[j][1:7],float))
            print(label,g,show(s))
    print('format fit_gate coarse_gate wet_r dry_r contrast_r wet_n dry_n contrast_n min_gain')
    for label,g,b in product(weights,base,base):
        gain=base[b]-fitted[label,g]
        print(label,g,b,*map(fd.base.sign,-gain),f'{gain.min():.16f}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
