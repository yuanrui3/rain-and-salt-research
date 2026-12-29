"""A finite exact check of expected regret with a single code."""
from fractions import Fraction as Q
from itertools import combinations, product

def vertex(rows):
    # Each active inequality has form dot(a,x) = b.
    a=[list(map(Q,row)) for row in rows]
    for i in range(len(a)):
        pivot=next((k for k in range(i,len(a)) if a[k][i]),None)
        if pivot is None:
            return None
        a[i],a[pivot]=a[pivot],a[i]
        a[i]=[x/a[i][i] for x in a[i]]
        for k in range(len(a)):
            if k!=i:
                a[k]=[x-a[k][i]*y for x,y in zip(a[k],a[i])]
    return tuple(row[-1] for row in a)

def solve(shared):
    # One risk probability or two, then the common regret upper bound.
    n=1 if shared else 2
    constraints=[]
    for i in range(n+1):
        for sign in (-1,1):
            bound=int(sign==1)
            constraints.append([sign*int(j==i) for j in range(n+1)]+[bound])
    for count,(column,forecast) in product((1,2),enumerate(((1,7,4),(4,7,1)))):
        gain=Q(2*sum(forecast[:count]),sum(forecast))-1
        index=0 if shared else column
        constraints.append([-gain*int(j==index) for j in range(n)]+[-1,-max(0,gain)])
    feasible=set()
    for active in combinations(constraints,n+1):
        x=vertex(active)
        if x and all(sum(a*b for a,b in zip(row[:-1],x))<=row[-1] for row in constraints):
            feasible.add(x)
    opt=min(x[-1] for x in feasible)
    return {x for x in feasible if x[-1]==opt}

if __name__=='__main__':
    assert __debug__
    assert solve(False)=={(Q(2,7),Q(5,7),Q(5,21))}
    assert solve(True)=={(Q(1,2),Q(5,12))}
    print('One code, worst expected regret: independent probabilities 5/21, shared lottery 5/12.')
