"""Exact cardinality search under six strict inequalities."""
from itertools import combinations
from fractions import Fraction
import numpy as np
from replay_joint_repair import fixture,scores,exact,direct,certify,R


def suffix(rows,k):
    table = [[None]*(k+1) for _ in range(len(rows)+1)]
    for i in range(len(rows),-1,-1):
        table[i][0] = (0,)*len(rows[0])
        for j in range(1,min(k,len(rows)-i)+1):
            take = tuple(a+b for a,b in zip(rows[i],table[i+1][j-1],strict=True))
            skip = table[i+1][j]
            table[i][j] = take if skip is None else tuple(map(max,take,skip))
    return table


def find(start,rows,upper,k):
    nodes = 0
    def visit(i,left,state,selected):
        nonlocal nodes
        if nodes>=500000:
            raise TimeoutError
        nodes += 1
        if any(x+y<=0 for x,y in zip(state,upper[i][left],strict=True)):
            return None
        if not left:
            return selected
        for j in range(i,len(rows)-left+1):
            child = tuple(map(int.__add__,state,rows[j]))
            got = visit(j+1,left-1,child,selected+(j,))
            if got is not None:
                return got
        return None
    try:
        return visit(0,k,start,()),nodes
    except TimeoutError:
        return 'unresolved',nodes


def control():
    rows = [(1,-2),(2,-4),(0,1),(0,1),(-3,5)]
    tab = suffix(rows,5)
    for i in range(len(rows)):
        for k in range(1,len(rows)-i+1):
            choices = list(combinations(rows[i:],k))
            assert tab[i][k]==tuple(max(sum(row[c] for row in choice) for choice in choices)
                                    for c in range(2))
    for k in range(6):
        target = next((ids for ids in combinations(range(5),k)
                       if all(sum(rows[j][c] for j in ids)>0 for c in range(2))),None)
        assert find((0,0),rows,tab,k)[0]==target


def setup(t,b,p):
    def vector(x,y):
        out = []
        for a,z in zip(x,y,strict=True):
            for v in (z,z-a,a-z):
                out.append(R.denominator*v-R.numerator*abs(v))
        return out
    initial = [vector(x,y) for x,y in zip(t,b,strict=True)]
    start = list(map(sum,zip(*initial,strict=True)))
    for j in (1,4):
        threshold = min(start[j:j+2])
        start[j] -= threshold
        start[j+1] -= threshold
    delta = [tuple(map(int.__sub__,vector(x,y),old)) for x,y,old in zip(t,p,initial,strict=True)]
    denom = list(map(sum,zip(*t,strict=True)))
    def importance(i):
        return max(Fraction(abs(p[i][j]-b[i][j]),denom[j]) for j in (0,1))
    order = sorted(range(len(t)),key=importance,reverse=True)
    return start,[delta[j] for j in order],order


def main():
    control()
    fields,rebuild = fixture()
    v,rows = scores(fields)
    start,changes,order = setup(*rows)
    table = suffix(changes,8)
    print('size nodes status')
    for k in range(9):
        result,n = find(start,changes,table,k)
        if k<=3:
            assert result is None
        if result is None:
            print(k,n,'infeasible')
            continue
        if result=='unresolved':
            print(k,n,result)
            return
        ids = [order[j] for j in result]
        assert certify(*rows)(ids) is not None
        actual = rebuild(ids)
        expected = fields[1].copy()
        expected[:,ids] = fields[2][:,ids]
        np.testing.assert_array_equal(actual,expected)
        raw,ints = scores(np.stack((fields[0],actual)))
        x,y = raw/raw[0].sum(axis=1)[None,:,None]
        e,m = exact(*ints)
        np.testing.assert_allclose(direct(x,y),np.array([e,m],float),rtol=0,atol=1e-11)
        assert min(m)>0 and all(a<b for a,b in zip(e,exact(*rows[:2])[0],strict=True))
        print(k,n,'feasible')
        print('bytes error_N error_R margin_N margin_R')
        print(7616+4*k,*(f'{float(q):.10f}' for q in (*e,*m)))
        return


if __name__=='__main__':
    main()
