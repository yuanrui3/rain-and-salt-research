"""Enumerate trajectory vertices independently of the forward filter."""
from fractions import Fraction as F
from itertools import combinations,product
from gap import filter_gap
from past import smooth


def solve(rows):
    matrix = [list(map(F,row)) for row in rows]
    for k in range(len(rows)):
        pivot = next((i for i in range(k,len(rows)) if matrix[i][k]),None)
        if pivot is None:
            return None
        matrix[k],matrix[pivot] = matrix[pivot],matrix[k]
        line = [x/matrix[k][k] for x in matrix[k]]
        matrix[k] = line
        for i,r in enumerate(matrix):
            if i!=k and r[k]:
                matrix[i] = [x-r[k]*y for x,y in zip(r,line)]
    return [r[-1] for r in matrix]


def vertices(initial,steps):
    # Variables are the entire trajectory of heat gaps. Eliminate the ice
    # columns using the heat balance and keep a separate zero-damping case.
    dim = len(steps)+1
    constraints = []
    def leq(terms,rhs):
        constraints.append(tuple(terms.get(i,0) for i in range(dim))+(rhs,))
    leq({0:1},initial[1])
    leq({0:-1},-initial[0])
    for j,(c,pair) in enumerate(steps,1):
        lo,hi = (0,initial[1]) if pair is None else pair
        lo = max(0,lo)
        if hi<lo:
            return None
        leq({j:1,j-1:-1},0)
        leq({j-1:1,j:-(1+c)},-c*lo)
        if c:
            leq({j:1+c,j-1:-1},c*hi)
        else:
            leq({j-1:-1},-lo)
    values = []
    for choice in combinations(constraints,dim):
        p = solve(choice)
        if p is not None and all(sum(a*x for a,x in zip(row,p))<=row[-1] for row in constraints):
            values.append(p)
    return [(min(v),max(v)) for v in zip(*values)] if values else None


def check(initial,steps):
    result = filter_gap(initial,steps)
    expected = vertices(initial,steps)
    assert smooth(initial,steps)==expected
    assert (result is None)==(expected is None)
    if result is None:
        return
    limits,*paths = result
    assert limits==expected[-1]
    for goal,(start,history) in zip(limits,paths,strict=True):
        assert initial[0]<=start<=initial[1]
        cold,warm = F(0),start
        for (c,obs),(u,x,y) in zip(steps,history,strict=True):
            assert cold+u==x+c*max(x,0)
            assert warm+u==y+c*max(y,0)
            assert x<=y
            ice = max(-x,0)-max(-y,0)
            assert obs is None or obs[0]<=ice<=obs[1]
            cold,warm = x,y
        assert warm-cold==goal


def run():
    choices = [None,(-2,-1),(-1,0),(0,1),(1,1),(1,2),(3,4)]
    count = 0
    for s in [(0,0),(0,2),(1,2)]:
        check(s,[])
        for a,b in product(choices,repeat=2):
            for c,d in [(0,1),(1,0),(1,2),(F(1,2),F(3,4))]:
                check(s,[(c,a),(d,b)])
                count += 1
    start = (F(2,5),)*2
    steps = [(1,(0,0)),(1,None),(1,(F(3,20),)*2)]
    check(start,steps)
    assert smooth(start,steps)[2]==(F(3,20),F(1,5))
    assert filter_gap(start,steps)[0]==(F(3,20),F(7,40))
    false = [steps[0],(1,(0,0)),steps[2]]
    check(start,false)
    assert filter_gap(start,false) is None
    # Known initial heats 0,1 and zero additive pulse give a single gap 1/2.
    relaxed = filter_gap((1,1),[(1,None)])
    assert relaxed[0]==(F(1,2),1)
    assert relaxed[1][1][0][0]==0 and relaxed[2][1][0][0]==-1
    # Nonuniform factors, delayed observation and disjoint earlier demands.
    check((0,3),[(F(1,3),(1,2)),(0,None),(F(7,2),(-1,2)),(2,(1,1))])
    check((1,1),[(1,(0,0)),(1,None),(1,(1,1))])
    tiny = F(1,2**55)
    assert (1+tiny)/2-F(1,2)==F(1,2**56)
    assert (1.+float(tiny))/2==.5
    for initial,seq in [((-1,1),[]),((2,1),[]),((0,1),[(-1,None)]),((0,1),[(1,(1,0))])]:
        try:
            filter_gap(initial,seq)
        except ValueError:
            continue
        raise AssertionError('malformed inputs accepted')
    print('PASS',count,'two-step polytope checks and missing-visit examples')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
