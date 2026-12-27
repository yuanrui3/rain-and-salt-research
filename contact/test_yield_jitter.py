"""Independent rounded output sets for errors in both the dial and the reading."""
from fractions import Fraction as Q
from itertools import product,combinations_with_replacement
from math import floor
from yield_precision import robust,robust_probes


def possible(x,p,c,t,delta,beta):
    def depth(a):
        return min(c,sum(max(0,v-a) for v in x))
    low = floor(depth(min(p,t+delta))-beta+Q(1,2))
    high = floor(depth(max(0,t-delta))+beta+Q(1,2))
    return set(range(low,high+1))


def reject(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError('Expected rejection')


def adversarial(x,p,c,delta,beta,grid=None):
    n = len(x)
    # Visit the two extreme records at every call. The search path must
    # be the same even if the actual whole reading differs within one side.
    paths = []
    for extreme in (min,max):
        path = []
        def ask(t):
            path.append(t)
            assert grid is None or (t*grid)%1==0
            return extreme(possible(x,p,c,t,delta,beta))
        f = robust(n,p,c,ask,delta,beta,grid)
        for t in set(range(p+1))|{Q(i,n+1) for i in range((p if p<10 else 1)*(n+1)+1)}:
            assert f(t)==min(c,sum(max(0,v-t) for v in x))
        paths.append(path)
    assert paths[0]==paths[1] and len(paths[0])<=p+1+(n-1).bit_length()


def feasible(n,a,b,q):
    try:
        robust_probes(n,a,b,q)
        return True
    except ValueError:
        return False


small = 0
for n,p in product(range(2,5),range(1,4)):
    for c in range(1,n*p+1):
        for x in combinations_with_replacement(range(p+1),n):
            for fraction in (Q(0),Q(1,2),Q(1)):
                a = Q(999,1000)*fraction/(4*n*(n-1))
                b = Q(999,1000)*(1-fraction)/(4*n-2)
                adversarial(x,p,c,a,b)
                small += 1
print('PASS',small,'near-limit cases with low and high replies')


# At the critical bound the last two members of the binary family collide.
# Replies can change only at a shifted half-integer crossing. Check both
# endpoints and the interior of every segment including exact ties.
collisions = 0
for n in (2,3,5,32):
    for fraction in (Q(0),Q(1,3),Q(1)):
        a,b = fraction/(4*n*(n-1)),(1-fraction)/(4*n-2)
        assert not feasible(n,a,b,None)
        x,y = (1,)*n,(1,)*(n-1)+(0,)
        cuts = {Q(0),Q(1)}
        for k in (n-1,n):
            for sign in (-1,1):
                cuts.add(1-sign*a-(Q(1,2)+sign*b)/k)
        edges = sorted(t for t in cuts if 0<=t<=1)
        for t in edges+[(v+w)/2 for v,w in zip(edges,edges[1:])]:
            assert possible(x,1,1,t,a,b)&possible(y,1,1,t,a,b)
        collisions += 1
print('PASS',collisions,'continuous boundary collisions')


# Check all grid points for each pair of consecutive candidate slopes.
cases = 0
for n in range(2,7):
    for a,b in ((Q(0),Q(0)),(Q(1,300),Q(1,100)),(Q(1,90),Q(1,20))):
        words = [(1,)*k+(0,)*(n-k) for k in range(1,n+1)]
        for q in range(1,81):
            columns = [[possible(x,1,1,Q(i,q),a,b) for x in words] for i in range(q+1)]
            ok = all(any(not (r[j]&r[j+1]) for r in columns) for j in range(n-1))
            assert ok==feasible(n,a,b,q)
            cases += 1
print('PASS',cases,'complete grid checks')
for q in (None,4096):
    for k in range(1,33):
        x = (64,)+(1,)*(k-1)+(0,)*(32-k)
        adversarial(x,255,64,Q(1,16000),Q(1,500),q)
for bad in ((1,0,0,None),(2,-1,0,None),(2,0,0,0),(2,.001,0,None)):
    reject(lambda:robust_probes(*bad))
print('PASS all 32 candidate slopes on free and fixed dials')

a,b = Q(1,16000),Q(1,500)
assert Q(1,2)/32+b/32+a==Q(63,4000)
assert (Q(1,2)-b)/31-a==Q(7937,496000)
assert feasible(32,0,0,2048) and not feasible(32,a,b,2048)
assert robust_probes(32,a,b,4096)[-1]==Q(65,4096)
assert not feasible(32,Q(1,3968),0,None)
assert not feasible(32,0,Q(1,126),None)
print('PASS printed critical bounds and 2048 versus 4096 example')
