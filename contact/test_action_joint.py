"""Verify marginal feasibility and duality independently for archived and fresh LP output."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from test_action_dependence import replay,bank,N

HERE = Path(__file__).parent
points = list(product(range(5),repeat=3))


def verify(order,sign,value,mass,y,cost):
    assert min(mass.values())>0 and set(mass)<=set(points) and sum(mass.values())==1
    for k in range(1,order+1):
        for axes in combinations(range(3),k):
            for labels in product(range(5),repeat=k):
                assert sum(w for x,w in mass.items() if tuple(x[j] for j in axes)==labels)==F(1,5**k)
    assert len(y)==(13 if order==1 else 61)
    for x in points:
        total = y[0]
        for j,v in enumerate(x):
            if v<4:
                total += y[1+4*j+v]
        if order==2:
            for k,(a,b) in enumerate([(0,1),(0,2),(1,2)]):
                if x[a]<4 and x[b]<4:
                    total += y[13+16*k+4*x[a]+x[b]]
        assert total<=sign*cost[x]
        if x in mass:
            assert total==sign*cost[x]
    primal = sum(w*cost[x] for x,w in mass.items())
    dual = y[0]+sum(y[1:13])/5+sum(y[13:],F(0))/25
    assert primal==sign*dual==value*8*N


def main():
    models = [bank(s) for s in (142,251)]
    cost = {}
    for row in (HERE/'action-dependence.txt').read_text().splitlines():
        r = row.split()
        if r[0]!='offset':
            continue
        xyz = tuple(map(int,r[1:4]))
        a,b = map(int,r[4:])
        assert tuple(sum(replay(m,xyz) for m in models))==(a,b)
        cost[tuple(t+2 for t in xyz)] = a-b
    assert set(cost)==set(points)
    from contextlib import redirect_stdout
    from io import StringIO
    from action_joint import main as search
    with redirect_stdout(StringIO()) as stream:
        search()
    assert certify(stream.getvalue(),cost)==certify((HERE/'action-joint.txt').read_text(),cost)


def certify(text,cost):
    values = []
    rows = iter(text.splitlines())
    for order,sign in product([1,2],[1,-1]):
        header = next(rows).split()
        assert header[:3]==['opt',str(order),str(sign)]
        value = F(header[3])
        values.append(value)
        mass = {}
        for line in rows:
            r = line.split()
            if r[0]=='dual':
                verify(order,sign,value,mass,list(map(F,r[1:])),cost)
                break
            x = tuple(map(int,r[1:4]))
            assert r[0]=='mass' and x not in mass
            mass[x] = F(r[4])
        else:
            raise AssertionError('missing dual')
    assert not list(rows)
    return values


if __name__=='__main__':
    main()
