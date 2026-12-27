"""Cross-check with the sign of cos(5760 theta), avoiding evaluations of pi."""
from fractions import Fraction as F
from math import isqrt
from normal_precision import inspect,records,encode,BOUND


def check(a,b):
    q=10**60
    dot=lambda a,b:sum(F(x)*F(y) for x,y in zip(a,b))
    assert dot(a,b)>0
    square=dot(a,b)**2/(dot(a,a)*dot(b,b))
    # sin(theta) < 0.0005 implies 0 <= theta < pi/5760.
    assert (1-square)*4000000<1
    k=isqrt((square*q*q).__floor__())
    low,high=F(k,q),F(k+1,q)
    for n in (2,2,2,2,2,2,2,3,3,5):
        assert F(9,10)<low<=high
        # Each polynomial is increasing above 0.9.
        fn={2:lambda x:2*x*x-1,3:lambda x:4*x**3-3*x,5:lambda x:16*x**5-20*x**3+5*x}[n]
        low=F(int(fn(low)*q//1),q)
        high=F(int(fn(high)*q//1)+1,q)
    assert low>0 or high<0
    return high<0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data=list(inspect())
    assert len(data)==516
    # The classification from platform floating-point math is diagnostic.
    # Verify the exact side, encoding changes and geometric acceptance.
    for fmt,wanted in [('json',(0,0)),('digits9',(128,59)),('f',(129,59)),('e',(129,63))]:
        batch=[row for row in data if row[2]==fmt]
        assert len(batch)==129
        assert (sum(r[-1] is None for r in batch),sum(r[3]!=r[4] for r in batch))==wanted
        for i,c,_,original,exact,near,angle in batch:
            if angle is not None and (angle>BOUND)!=exact:
                assert near
                print('near-boundary disagreement',fmt,i,c,angle)

    sources={(i,c):(a,b) for i,c,a,b in records()}
    assert len(sources)==129
    rejected=0
    for i,c,fmt,original,exact,near,angle in data:
        a,b=sources[i,c]
        u,v=encode(a,fmt),encode(b,fmt)
        assert check(a,b)==original and check(u,v)==exact
        eps=F(1,10**10)
        valid=all((1-eps)**2<sum(F(t)**2 for t in w)<(1+eps)**2 for w in (u,v))
        assert valid==(angle is not None)
        rejected+=not valid
    print('PASS all stored angles and exact squared norm screens',len(data),'cases',rejected,'rejected')

    # Retrospective. A decoder restricted to the two stored vectors must
    # give all rows with the same key the same answer.
    from pathlib import Path
    table=Path(__file__).with_name('NormalPrecision.md').read_text().splitlines()
    rows=[]
    labels=['Round-trip JSON','Nine significant decimal digits','Binary32','Binary16']
    for fmt,label in zip(('json','digits9','f','e'),labels):
        batch=[r for r in data if r[2]==fmt]
        assert {(i,c) for i,c,*_ in batch}==set(sources)
        assert all(r[3]==r[4] for r in batch if r[-1] is not None)
        if fmt=='json':
            assert sum(r[5] for r in batch)==105
        groups={}
        for i,c,_,original,exact,near,angle in batch:
            key=tuple(encode(v,fmt) for v in sources[i,c])
            groups.setdefault(key,[]).append((original,angle))
        mixed=[g for g in groups.values() if len({s for s,_ in g})==2]
        assert all(a is None for g in mixed for _,a in g)
        errors=sum(min(sum(s==k for s,_ in g) for k in (True,False)) for g in mixed)
        rows.append(f'| {label} | {len(batch)} | {sum(r[-1] is None for r in batch)} | {sum(r[3]!=r[4] for r in batch)} |')
        rows.append(f'| {label} | {len(groups)} | {len(mixed)} | {sum(map(len,mixed))} | {errors} |')
    assert sorted(rows)==sorted(line for line in table if line.startswith(tuple('| '+label+' |' for label in labels)))
    print('PASS both precision tables and validity of collision groups')
