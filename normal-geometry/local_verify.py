"""Independent verification by exact symmetric elimination and direct lamp projection."""
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPS = F(224,2**80)


def symmetric(q):
    a,b,c,d,e,f = q
    return ((a,b,d),(b,c,e),(d,e,f))


def eliminate(matrix):
    """A zero diagonal requires a zero row. Positive pivots give Schur complements."""
    a = [list(map(F,row)) for row in matrix]
    while a:
        row = a.pop(0)
        pivot = row.pop(0)
        assert pivot>=0
        if pivot==0:
            assert all(x==0 for x in row)
        for i,r in enumerate(a):
            assert r.pop(0)==row[i]
            if pivot:
                for j in range(len(r)):
                    r[j] -= row[i]*row[j]/pivot


def project(q,x,y):
    v = (x,y,F(1))
    assert x*x+y*y<=1
    total = sum(r*s*t for r,row in zip(v,symmetric(q)) for s,t in zip(row,v))
    return F(total,sum(r*r for r in v))


def check(q,sign,t,b,x,y):
    assert t>=0 and sign in (-1,1)
    matrix = [[sign*v for v in row] for row in symmetric(q)]
    for j,c in enumerate((-1,-1,1)):
        matrix[j][j] -= b+c*t
    eliminate(matrix)
    assert sign*project(q,x,y)>=b


def validate(text,common,sites):
    lines = iter(text.splitlines())
    def get(*prefix):
        data = next(lines).split()
        assert data[:len(prefix)]==list(map(str,prefix))
        return tuple(map(F,data[len(prefix):]))
    results = {}
    for frost in ('byte','continuous'):
        for group in ('all','omit30'):
            assert not get('case',frost,group)
            qs = {}
            for k in (0,1):
                for j in range(16):
                    q = get('matrix',k,j)
                    qs[k,j] = q
                    assert tuple(project(q,*p) for p in [(1,0),(0,1)])==sites[frost,group,k,j]
                for h,v in enumerate(common[frost,group,k]):
                    assert sum(qs[k,j][h] for j in range(16))==16*v
            sides = {}
            for sign in (1,-1):
                fields = {}
                limits = []
                for k in (0,1):
                    lower = F(0)
                    for j in range(16):
                        t,b,x,y = get('certificate',sign,k,j)
                        check(qs[k,j],sign,t,b,x,y)
                        fields[k,j] = x,y
                        lower += b
                    limits.append(lower/16)
                idx,a,b = get('bound',sign)
                assert idx in (0,1)
                achieved = [max(sum(sign*project(qs[k,j],*fields[p,j])
                                    for j in range(16))/16 for k in (0,1)) for p in (0,1)]
                assert idx==achieved.index(min(achieved))
                assert a==min(limits)-EPS and b==min(achieved)+EPS and a<=b
                sides[sign] = (a,b)
            lo,hi = sides[1]
            a,b = sides[-1]
            assert lo<=-a
            status = ('positive' if lo>0 else 'negative' if a>0 else
                      'mixed' if hi<0 and b<0 else 'unresolved')
            results[frost,group] = lo,hi,-b,-a,status
    assert next(lines,None) is None
    return results


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from local_score import recover_controls
    assert len(validate((HERE/'local.txt').read_text(),*recover_controls()))==4
    print('PASS rational pivots, both shared witnesses and all archived projections')
