"""Independent integer-scale subset optimization and exhaustive small controls."""
from itertools import product,combinations
from fractions import Fraction as F
from schedule_fault import HERE,PLAN,sha256,records,attack,first,TOL,summarize

assert __debug__ and sha256((HERE/'ScheduleFaultPlan.md').read_bytes()).hexdigest()==PLAN


def dynamic(d,choices):
    totals = [0]
    for pair,b in zip(d,choices,strict=True):
        new = [x+pair[b] for x in totals]
        new.append(new[-1])
        for j,v in enumerate(totals,1):
            new[j] = max(new[j],v+pair[1-b])
        totals = new
    return totals


def score(d,policy,ids):
    return sum(v[b ^ (i in ids)] for i,(v,b) in enumerate(zip(d,policy,strict=True)))


def brute(d,policy,k):
    return max(score(d,policy,set(sub)) for j in range(k+1)
               for sub in combinations(range(len(d)),j))


for pairs in product([(0,0),(-2,1),(3,-1),(-1,2)],repeat=3):
    best = [min(brute(pairs,p,k) for p in product([0,1],repeat=3)) for k in range(4)]
    assert best==dynamic(pairs,[int(a>b) for a,b in pairs])
    for p in product([0,1],repeat=3):
        exact = [brute(pairs,p,k) for k in range(4)]
        assert exact==dynamic(pairs,p)==attack(pairs,p)[2]
assert first([-TOL,-TOL])==0 and first([-2*TOL,-TOL])==1
assert first([-2*TOL,-2*TOL])==2
saved = (HERE/'schedule-fault.txt').read_text().splitlines()[1:]
assert len(saved)==6
for (arm,costs,den,policy,archive),line in zip(records(),saved,strict=True):
    fields = line.split()
    assert fields==[arm,*map(str,summarize(costs,den,policy,archive))]
    scale = max(v.denominator for d in costs for pair in d for v in pair)
    rows = [[tuple(int(z*scale) for z in pair) for pair in d] for d in costs]
    n = len(policy)
    fixed,optimal = [],[]
    for d in rows:
        fixed.append(dynamic(d,policy))
        optimal.append(dynamic(d,[int(a>b) for a,b in d]))
    def boundary(curves):
        return next((j for j in range(n+1) if max(c[j] for c in curves)*10**9 >= -scale*n),n+1)
    assert [boundary(fixed),boundary(optimal)]==list(map(int,fields[6:8]))
    for j in (0,1):
        assert fixed[j]==[int(v*scale) for v in attack(costs[j],policy)[2]]
        assert abs(F(max(c[j] for c in optimal),scale*n)-F(fields[11+j]))<F(1,10**15)
    zero = [score(d,policy,set()) for d in rows]
    singles = [[score(d,policy,{i}) for d in rows] for i in range(n)]
    assert sum(u!=zero for u in singles)==int(fields[4])
    assert sum(max(u)*10**9 < -scale*n for u in singles)==int(fields[5])
    ids = set(map(int,fields[8].split(','))) if fields[8]!='-' else set()
    assert len(ids)==int(fields[6])
    for j,d in enumerate(rows):
        assert abs(F(score(d,policy,ids),scale*n)-F(fields[9+j]))<F(1,10**15)
    ratios = [F(sum(map(min,d)),scale)/z for d,z in zip(rows,den)]
    assert ['rough','normal'][ratios.index(max(ratios))]==fields[1]
    best = max(F(a,scale)/b for a,b in zip(zero,den))
    assert (best==max(ratios))==bool(int(fields[2]))
