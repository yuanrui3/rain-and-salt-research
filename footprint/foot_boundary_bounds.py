"""Sufficient sign certificates using only codes, support and optional equality."""
from foot_boundary_bits import frames,code,np,sha256,HERE

PLAN='1422e6f06b3ba243897f55366fe9ac704e78a488cf4b4b602d1c4821848c0417'

def limits(i,j,L,equal):
    assert not np.any(equal & (i!=j))
    a,b=np.minimum(i,j),np.maximum(i,j)
    low=np.maximum(0,2*(b-a)-2)
    high=np.minimum(2*L,2*b+1)-np.maximum(0,2*a-1)
    return low,np.where(equal,0,high)

def certify(records,L,use):
    (a,b,old,same),(x,y,new,match)=records
    assert not (new&~old).any()
    lo,hi=limits(a,b,L,same&use)
    low,high=limits(x,y,L,match&use)
    observed=(low[new].sum()*old.sum()>hi[old].sum()*new.sum())
    retained=(high[new].sum()<lo[new].sum())
    sure=(low[new]>hi[new]).any()
    never=(high[new]<=lo[new]).all()
    return tuple(map(int,(observed,retained,observed and retained,sure,never,not(sure or never))))

def coded(data,L):
    def convert(p):
        return np.array([code(float(z).as_integer_ratio(),L)[0] for z in p])
    return [(convert(p),convert(q),keep,~active&keep) for keep,active,p,q in data]

def main():
    assert __debug__ and sha256((HERE/'BoundaryBoundsPlan.md').read_bytes()).hexdigest()==PLAN
    print('bits equality observed retained reversal increase none unknown')
    cases=[frames(seed) for seed in range(201)]
    for bits in range(4,17):
        L=2**bits-1
        records=[coded(v,L) for v in cases]
        for use in (False,True):
            print(bits,int(use),*np.sum([certify(r,L,use) for r in records],axis=0))

if __name__=='__main__':
    main()
