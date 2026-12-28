"""Distance interval witnesses and independent reduction over aggregate records."""
from io import StringIO
from contextlib import redirect_stdout
from foot_boundary_bounds import HERE,main,frames,coded,certify,limits,np

def corners(i,j,L):
    a=np.clip(2*i[:,None]+np.array([-1,1]),0,2*L)
    b=np.clip(2*j[:,None]+np.array([-1,1]),0,2*L)
    gaps=abs(a[:,:,None]-b[:,None,:]).reshape(len(i),4)
    overlap=(a[:,1]>=b[:,0])&(b[:,1]>=a[:,0])
    return np.where(overlap,0,gaps.min(axis=1)),gaps.max(axis=1)

assert __debug__
for L in (1,3,15,255):
    a,b=np.indices((L+1,L+1)).reshape(2,-1)
    expected=corners(a,b,L)
    assert np.array_equal(expected,limits(a,b,L,False))
    assert expected[1][0]==expected[1][-1]==1
    assert not expected[0][abs(a-b)==1].any()
v=np.array([0])
yes=np.array([True])
same=v,v,yes,yes
assert certify((same,same),15,True)==(0,0,0,0,1,0)
assert certify((same,same),15,False)==(0,0,0,0,0,1)
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'foot-boundary-bounds.txt').read_text()
stored=iter(buf.getvalue().splitlines()[1:])
cases=[frames(i) for i in range(201)]
for bits in range(4,17):
    L=2**bits-1
    assert 1/(2*L)>1e-12
    stats=[[],[]]
    for data in cases:
        rec=coded(data,L)
        before,after=[v[0] for v in data]
        raw=[abs(p-q) for _,_,p,q in data]
        diff=(raw[1]-raw[0])[after]
        assert raw[1][after].mean()>raw[0][before].mean() and diff.mean()<0
        any_up=(diff>1e-12).any()
        for use in (0,1):
            ranges=[]
            for (i,j,mask,equal),truth in zip(rec,raw,strict=True):
                low,high=corners(i,j,L)
                if use:
                    low[equal]=high[equal]=0
                assert np.all((low<=truth*2*L+1e-9)&(truth*2*L<=high+1e-9))
                ranges.append((low,high))
            (x,X),(y,Y)=ranges
            # Taking the earlier upper endpoints and later lower endpoints
            # minimizes every site change together. Reverse for all maxima.
            lower=(y-X)[after]
            upper=(Y-x)[after]
            obs=y[after].mean()>X[before].mean()
            fixed=upper.mean()<0
            yes=lower.max()>=1
            no=upper.max()<=0
            check=(obs,fixed,obs and fixed,yes,no,not(yes or no))
            assert check==certify(rec,L,bool(use))
            assert not yes or any_up
            assert not no or not any_up
            if not (yes or no):
                assert lower.max()<=0<upper.max()
            stats[use].append(check)
    for use in (0,1):
        assert [bits,use,*np.sum(stats[use],axis=0)]==list(map(int,next(stored).split()))
assert next(stored,None) is None
