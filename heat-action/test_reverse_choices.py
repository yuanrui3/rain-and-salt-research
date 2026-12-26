"""Compare reverse and forward minima with enumeration and damaged reports."""
from itertools import combinations,product
from fractions import Fraction as Q
from random import Random
from reverse_choices import check_report,reverse
from order_score import compare,describe


def minimum(cells,m):
    for n in range(m):
        for points in combinations(range(1,m),n):
            occupied = set()
            for r in cells:
                occupied.add(sum(r>=p for p in points))
            if len(occupied)==len(cells):
                return n+1
    return None


total = 0
for m in range(2,7):
    for counts in product(range(3),repeat=m):
        ranks = [i for i,q in enumerate(counts) for _ in range(q)]
        rows = [(i,[(2,0,0)]*counts[i]) for i in reversed(range(m))]
        n,conflict,_ = reverse(rows,(),'paired')
        assert n==minimum(ranks,m)
        if 2 in counts:
            assert conflict==(counts.index(2),(2,0))
        total += 1


def example(m,s,cells,cap):
    # One key, one change per occupied cell, staggered within the cells.
    q = 2*m+1
    cuts = [(Q(r*q+i+1,m*q),Q(r*q+i+1,m*q)) for i,r in enumerate(cells)]
    steps = [[(0,i,i+1)] for i in range(len(cells))]
    branches = {2:(cuts,steps,None,[[(i,i) for i in range(len(cells)+1)]])}
    points = tuple(cells[1:])
    summary,bound = compare(branches,points,m,s)
    doc = describe(summary,bound,cap)
    args = branches,points,m,s,cap
    check_report(doc,*args)
    return doc,args


rng = Random(246)
for _ in range(200):
    m = rng.randint(3,20)
    example(m,rng.randrange(1,m),sorted(rng.sample(range(m),rng.randrange(m+1))),rng.randrange(1,m))
bad = 0
for cells,s in [([1,3],2),([2,5],1),([4,5],2),([0],5)]:
    doc,args = example(10,s,cells,3)
    for line in doc.splitlines():
        if line.startswith(('| original','| paired','| separate','First ','The paired condition','Superimposing')):
            for altered in ('',line+'!',line+'\n'+line):
                try:
                    check_report(doc.replace(line,altered),*args)
                except (AssertionError,ValueError):
                    bad += 1
                else:
                    raise AssertionError('Altered evidence accepted')
print('PASS',total,'enumerated reverse minima, 200 invented reports and',bad,'report corruptions')

# Co-located distinct keys, empty histories, same-cell failures, multiple
# forecasts and multiple violated records. Check the first witness as well.
from choices import minimum as forward
tallies = [0,0,0]
for _ in range(250):
    m = rng.randint(3,32)
    s = rng.randrange(1,m)
    branches,rows = {},[]
    for branch in (2,3,4):
        steps,cuts,histories = [],[],[[(0,0)] for _ in range(6)]
        for r in sorted(rng.sample(range(m),rng.randrange(m+1))):
            i = len(cuts)+1
            cuts.append((Q(r*100+2*i,m*100),Q(r*100+2*i+1,m*100)))
            step = []
            for k in rng.sample(range(6),rng.randint(1,4)):
                rows.append((r,(branch,k)))
                step.append((k,histories[k][-1][1],i))
                histories[k].append((i,i))
            steps.append(step)
        branches[branch] = cuts,steps,None,histories
    points = forward(sorted(rows)).points
    summary,upper = compare(branches,points,m,s)
    cap = rng.randint(1,m)
    check_report(describe(summary,upper,cap),branches,points,m,s,cap)
    tallies[0] += summary[2].conflict is not None
    tallies[1] += summary[2].records is not None
    tallies[2] += summary[1].baseline[1]>0
assert all(tallies)
print('PASS 250 multibranch comparisons, paired collisions, feasible, separate violations',tallies)
