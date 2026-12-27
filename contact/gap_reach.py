"""Minimal conflicts from clipped unit shifts at stride two."""
from mixed_wash import closure
from gap_certificate import literal,extract
from gap_family import propagate


def check(t):
    n,r,m = 4*t,t,2*t
    def shifted(*moves):
        row = tuple(range(n+1))
        for delta in moves:
            step = 1 if delta>0 else -1
            table = tuple(min(n,max(0,x+step)) for x in range(n+1))
            for _ in range(abs(delta)):
                row = tuple(map(table.__getitem__,row))
        return tuple(row)
    a,b = m+r,m-r+t-2
    rows = [shifted(-n,a),shifted(-n,b)]
    assert rows==[(a,)*(n+1),(b,)*(n+1)]
    for start in range(0,2*t-2,2):
        row = shifted(-start,n-2,-(n-2-m))
        assert row==tuple(m+min(2,max(0,x-start)) for x in range(n+1))
        rows.append(row)
    if t<=4:
        assert set(rows)<=closure(n,())
    dense = [row[:2*t-1] for row in rows]
    sparse = [row[::2] for row in dense]
    assert len(extract(sparse,n,r,1))==t+1
    for family,d,ok in [(sparse,1,False),(dense,1,True),(sparse,2,True)]:
        assert (propagate(family,n,r,d)[0] is not None)==ok
        if t<=5:
            assert literal(family,n,r,d)==ok
    for j in range(t+1):
        kept = sparse[:j]+sparse[j+1:]
        assert propagate(kept,n,r,1)[0] is not None
        if t<=5:
            assert literal(kept,n,r,1)
        cut = 0 if j==0 else t if j==1 else j-1
        y = [m+i-(i>=cut) for i in range(t)]
        assert 0<=min(y)<=max(y)<=n
        for row in kept:
            err = [v-x for v,x in zip(y,row,strict=True)]
            assert max(map(abs,err))<=r
            assert all(abs(u-v)<=1 for u,v in zip(err,err[1:]))
    return len(rows)


if __name__=='__main__':
    print('readings minimum_conflict')
    for t in range(2,65):
        print(t,check(t))
