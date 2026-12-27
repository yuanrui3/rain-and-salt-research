"""Audit whether a shared phase can expose a hidden schedule change."""
from fractions import Fraction as F
from math import floor
import numpy as np
from coarse_blend import inputs,S
from coarse_intervals import tests,sweep,intervals

HALF=F(1,2)


def masks(a,b):
    rough=(a[...,3]!=b[...,3]).any(-1)
    normal=(a[...,:3]!=b[...,:3]).any((-1,-2))
    return rough,normal


def main():
    tests()
    _,raw,code,gate,_,_=inputs()
    left,right=raw[:,:2],raw[:,2:]
    num=lambda x:F.from_float(float(x*255))
    entries=[]
    for i,j in np.ndindex(left.shape):
        a,b=num(left[i,j]),num(right[i,j])
        assert floor(a+HALF)==code[i,j]==code[i,j+2]==floor(b+HALF)
        assert abs(a-b)<1
        if left[i,j]!=right[i,j]:
            entries.append((i,j,a,b))
    def material(x):
        return S.material(x,gate,'neural')
    ra,na=masks(material(left),material(right))
    print('continuous order frost open rough normal either')
    for j,name in enumerate(['wet','dry']):
        diff=left[:,j]!=right[:,j]
        print('continuous',name,diff.sum(),(diff&(gate[:,j]>0)).sum(),
              ra[:,j].sum(),na[:,j].sum(),(ra[:,j]|na[:,j]).sum())
    groups={name:[] for name in ['byte','open','rough','normal','either']}
    for i,j,a,b in entries:
        for x,y in intervals(a,b):
            mid=(x+y)/2
            first,second=floor(a+mid),floor(b+mid)
            assert abs(first-second)==1
            f=np.array([first,second])/255.
            pair=S.material(f,np.full(2,gate[i,j]),'neural')
            r,n=masks(pair[:1],pair[1:])
            # Store the active subset as an equivalent interval on the phase axis.
            for key,on in zip(groups,[True,gate[i,j]>0,r[0],n[0],r[0] or n[0]],strict=True):
                if on:
                    groups[key].append((i,j,1-y,1-x))
    print('field wet dry zero_width half_left half_right peak integral')
    for name,items in groups.items():
        pairs=[(a,b) for i,j,a,b in items]
        parts,mean=sweep(pairs)
        if name=='byte':
            direct,expected=sweep([(a,b) for i,j,a,b in entries])
            assert direct==parts and expected==mean
        empty=sum(y-x for x,y,n in parts if not n)
        lo,hi,active=next(row for row in parts if row[0]<=HALF<row[1])
        assert active==0
        counts=[len({i for i,k,a,b in items if k==j}) for j in (0,1)]
        print(name,*counts,*(f'{float(x):.16f}' for x in (empty,lo,hi)),
              max(n for x,y,n in parts),f'{float(mean):.16f}')
        print('exact',name,empty,lo,hi,mean)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
