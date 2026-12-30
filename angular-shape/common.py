"""Common cubic checks for the synthetic angular quantizer."""
from itertools import combinations
from levels import run,original,encode,NODES,r,ZERO,ONE,cardinal


def polynomial(ids,values):
    return tuple(sum((v*c for v,c in zip(values,col)),ZERO)
                 for col in zip(*(cardinal(ids,i) for i in ids)))


def feasible(p,lo,hi):
    return not min(p) < ZERO and all(not (v<a or b<v) for a,b,v in
        zip(lo,hi,(p[0]+x*(p[1]+x*(p[2]+x*p[3])) for x in NODES)))


def det(mat):
    (a,b,c),(d,e,f),(g,h,i)=mat
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)


def vertices(lo,hi):
    rows=[((ONE,x*x,x*x*x),v) for x,a,b in zip(NODES,lo,hi) for v in (a,b)]
    rows.extend((tuple(r(int(i==j)) for i in range(3)),ZERO) for j in range(3))
    for three in combinations(rows,3):
        mat,values=zip(*three)
        d=det(mat)
        if d==ZERO:
            continue
        a,b,c=(det([row[:i]+(v,)+row[i+1:] for row,v in three])/d for i in range(3))
        result=(a,ZERO,b,c)
        if feasible(result,lo,hi):
            yield result


def check():
    results=run()
    assert len(results)==16
    for label,items in results.items():
        strict,bits,relaxed=label
        n=2**bits-1
        codes=[encode(v,n) for v in original(strict)]
        radius=max(pair[0] for pair in items)
        lo=[r(2*i-relaxed,2*n)*(ONE-radius) for i in codes]
        hi=[r(2*i+relaxed,2*n)*(ONE+radius) for i in codes]
        if radius==ZERO:
            p=next(vertices(lo,hi),None)
        else:
            assert items[1][0]==radius
            ids,=items[1][1]
            p=polynomial(ids,[a[i] for i,a in zip(ids,(lo,hi,lo,hi))])
        assert p is not None and feasible(p,lo,hi)
        values = {
            (0,0):('2.699413','2.699413','2.333233','2.470244'),
            (0,1):('0.000000','1.339286','1.975292','2.447843'),
            (1,0):('2.699413','2.699413','2.328979','2.465375'),
            (1,1):('0.000000','1.339286','1.971053','2.442975')}
        assert f'{100*radius.decimal():.6f}' == values[strict,relaxed][(8,10,12,16).index(bits)]
        assert items[0][0] < r(1,100)
        assert (radius==ZERO) == (relaxed==1 and bits==8)
        assert radius==items[1][0]
        if radius!=ZERO:
            assert ids==((0,2,3,6) if relaxed and bits==10 else (0,1,3,6))
        assert (r(2,100)<radius)==(not relaxed or bits==16)
        assert items[0][2]==(0,0,0)
        assert items[1][2]==(((0,0,0),(8,0,0),(15,0,0),(15,9,0)) if relaxed else
                             ((15,10,0),(15,10,0),(15,8,0),(15,9,0)))[(8,10,12,16).index(bits)]
        excluded=[]
        for i,x in enumerate(NODES):
            v=p[0]+x*(p[1]+x*(p[2]+x*p[3]))
            code=codes[i]
            a,b=r(2*code-relaxed,2*n),r(2*code+relaxed,2*n)
            # Choose a compatible preimage of this code for the same curve.
            for extra in (ZERO,r(1,10**8)):
                t=radius+extra
                left=max(a,v/(ONE+t))
                right=min(b,v/(ONE-t))
                assert not right<left
                reading=(left+right)/r(2)
                assert not reading*t<abs(v-reading)
                if encode(reading,n)!=code:
                    assert extra==ZERO and relaxed and code%2 and left==right
                    assert i in ids and v in (lo[i],hi[i])
                    excluded.append(i)
        expected={(0,12,1):[1], (1,12,1):[1,6], (1,16,1):[3,6]}
        assert excluded==expected.get(label,[])
        print(strict,bits,relaxed,f'{100*radius.decimal():.6f}',excluded)


if __name__=='__main__':
    check()
