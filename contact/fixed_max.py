"""Enumerate all ordered pairs up to reversal by applying the finite set of past maps."""
import numpy as np
from fixed_pair import HORIZONS


def maxima():
    maps={bytes(range(256))}
    for _ in range(16):
        maps|={m.translate(t) for m in maps for t in (bytes([0])+bytes(range(255)),bytes(range(1,256))+bytes([255]))}
    assert len(maps)==525
    f=np.array([list(m) for m in sorted(maps)],dtype=np.int32)
    i,j=np.triu_indices(256)
    out=np.zeros((len(HORIZONS),len(i)),dtype=int)
    for l in range(0,len(i),512):
        r=l+512
        a=f[:,i[l:r]].T
        b=f[:,j[l:r]].T
        for ix,h in enumerate(HORIZONS):
            code=(b-a)*257+np.where((a==b)|((a>=h)&(b<=255-h)),256,a)
            code.sort(axis=1)
            out[ix,l:r]=1+(code[:,1:]!=code[:,:-1]).sum(axis=1)
    for h,row in zip(HORIZONS,out):
        k=row.argmax()
        yield h,int(row[k]),(int(i[k]),int(j[k])),int(2*(row==row[k]).sum()-((i==j)&(row==row[k])).sum())


if __name__=='__main__':
    for ans in maxima():
        print(ans)
