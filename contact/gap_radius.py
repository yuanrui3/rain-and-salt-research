"""Check the sharp amplitude threshold for isolated ramps and constants."""
from gap_certificate import literal,extract
from gap_family import propagate


def check(t):
    n,m,r = 4*t,2*t,t//2
    for smaller in range(r):
        assert 2*smaller<t-1
    dense = [(m+r,)*(2*t-1),(m-r+t-2,)*(2*t-1)]
    for k in range(1,t):
        base = m+max(t-3-r,k-1-r)
        assert 0<=base<=n-2
        dense.append(tuple(base+min(2,max(0,i-2*(k-1))) for i in range(2*t-1)))
    assert all(0<=min(x)<=max(x)<=n for x in dense)
    sparse = [x[::2] for x in dense]
    assert len(extract(sparse,n,r,1))==t+1
    assert propagate(dense,n,r,1)[0] is not None
    assert propagate(sparse,n,r,2)[0] is not None
    if t<=5:
        assert not literal(sparse,n,r,1)
    for j in range(t+1):
        kept = sparse[:j]+sparse[j+1:]
        assert propagate(kept,n,r,1)[0] is not None
        if t<=5:
            assert literal(kept,n,r,1)
        cut = 0 if j==0 else t if j==1 else j-1
        witness = tuple(m+i-(i>=cut) for i in range(t))
        assert 0<=min(witness)<=max(witness)<=n
        for x in kept:
            errors = [a-b for a,b in zip(witness,x,strict=True)]
            assert max(map(abs,errors))<=r
            assert all(abs(a-b)<=1 for a,b in zip(errors,errors[1:]))
    return r


if __name__=='__main__':
    print('readings radius')
    for t in range(2,129):
        print(t,check(t))
