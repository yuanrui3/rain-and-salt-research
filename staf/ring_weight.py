"""Exact continuum of relative weights for vertical residuals."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
from ring_decode import make,category,volume

CHECKS = (F(0),F(1,3),F(1))


def frontier(indices,box,own,y):
    # For one opposing template, keep larger own distances and
    # smaller opposing distances. Future coordinate maxima preserve this.
    states = {(0,)*(len(own)+1)}
    for i in indices:
        choices = [(abs(v-y[i]),*(abs(v-x[i]) for x in own))
                   for v in range(box[i][0],box[i][1]+1)]
        pool = {tuple(map(max,a,b)) for a in states for b in choices}
        states = set()
        for row in sorted(pool,key=lambda a:(a[0],-sum(a[1:]))):
            if not any(all(x>=z for x,z in zip(old[1:],row[1:])) for old in states):
                states.add(row)
    return states


def options(box,own,opp,vertical):
    side = sorted(set(range(len(box)))-set(vertical))
    return set().union(*(set(product(frontier(side,box,own,y),
                                     frontier(vertical,box,own,y))) for y in opp))


def loss(options,w):
    p,q = w.numerator,w.denominator
    return min(max(q*a[0],p*b[0])-min(max(q*i,p*j) for i,j in zip(a[1:],b[1:]))
               for a,b in options)


def breaks(options):
    # Every distance is the maximum of a constant and a line through zero.
    return {F(0),F(1)}|{F(x,y) for a,b in options for x in a for y in b if 0<x<y}


def probes(points):
    seq = sorted(points)
    for j,x in enumerate(seq):
        if j:
            yield (seq[j-1]+x)/2
        yield x


def direct(box,own,opp,vertical,w):
    # Separate integer-ball computation. Count uncovered reading vectors
    # by inclusion-exclusion, with no pruning of measurement profiles.
    mult = [w.numerator if i in vertical else w.denominator for i in range(len(box))]
    def limit(x):
        return max(k*max(abs(a-v),abs(b-v)) for k,(a,b),v in zip(mult,box,x))
    def clip(bounds,x,r):
        result = []
        for k,(a,b),v in zip(mult,bounds,x):
            if k:
                a,b = max(a,v-r//k),min(b,v+r//k)
            if a>b:
                return ()
            result.append((a,b))
        return result
    def uncovered(bounds,t):
        if not t:
            return True
        total = 0
        for mask in range(1<<len(own)):
            remain = bounds
            for j,z in enumerate(own):
                if mask>>j&1:
                    remain = clip(remain,z,t-1)
                    if not remain:
                        break
            if remain:
                total += (-1)**mask.bit_count()*volume(remain)
        assert 0<=total<=volume(bounds)
        return total>0
    bound = min(map(limit,own))
    best = min(map(limit,opp))
    for r in range(best+1):
        if r-bound>=best:
            break
        for y in opp:
            region = clip(box,y,r)
            if not region:
                continue
            for t in range(bound,max(-1,r-best),-1):
                if uncovered(region,t):
                    best = r-t
                    break
    return best


def controls():
    box = ((0,2),(0,2))
    points = list(product(range(3),repeat=2))
    for i,j in product(range(9),repeat=2):
        own = [points[i],points[(i+3)%9]]
        opp = [points[j],points[j]]
        opts = options(box,own,opp,[1])
        for w in probes(breaks(opts)|set(CHECKS)):
            def cost(x,bank):
                return min(max(abs(x[0]-y[0])*w.denominator,abs(x[1]-y[1])*w.numerator)
                           for y in bank)
            brute = min(cost(x,opp)-cost(x,own) for x in points)
            assert loss(opts,w)==brute==direct(box,own,opp,[1],w)
    single = options(((0,0),(0,0)),[(0,2)],[(1,0)],[1])
    assert F(1,2) in breaks(single)
    assert [loss(single,w) for w in (F(0),F(1,2),F(1))]==[1,0,-1]


def merged(labels,points):
    cuts = sorted(points)
    first = 0
    for j,value in enumerate(labels):
        if j+1<len(labels) and labels[j+1]==value:
            continue
        left = ('(' if first%2 else '[')+str(cuts[first//2])
        right = str(cuts[(j+1)//2])+(')' if j%2 else ']')
        yield left+','+right,*value
        first = j+1


def main():
    from ring_phase import build
    here = Path(__file__).resolve().parent
    study = runpy.run_path(str(here.parent/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    prior = [s.split() for s in (here/'ring-decode.txt').read_text().splitlines()]
    allopts = {}
    points = set(CHECKS)
    vertical = tuple(range(4,80,5))
    for m,b in product(range(2),repeat=2):
        key = 'RN'[m]+'RN'[b]
        group = []
        for panel in data:
            centers = [[make(panel[h,2*s+b])[0] for s in range(3)] for h in range(2)]
            for h,s in product(range(2),range(3)):
                _,box,_ = make(panel[h,2*s+m])
                own,opp = centers[h],centers[1-h]
                opts = options(box,own,opp,vertical)
                for w in CHECKS:
                    assert loss(opts,w)==direct(box,own,opp,vertical,w)
                group.append(opts)
                points.update(breaks(opts))
        assert len(group)==96
        allopts[key] = group
    ticks = list(probes(points))
    allopts['all'] = sum(allopts.values(),[])
    print('group interval correct tie wrong')
    for key,group in allopts.items():
        counts = []
        for w in ticks:
            values = [category(loss(opts,w)) for opts in group]
            counts.append(tuple(values.count(j) for j in range(3)))
        for row in merged(counts,points):
            print(key,*row)
        for w in CHECKS:
            freq = counts[ticks.index(w)]
            if key!='all' and w!=F(1,3):
                old, = [s for s in prior if s[:3]==[str(4+int(w)),*key]]
                assert list(freq)==list(map(int,old[6:9]))
            print('check',key,w,*freq)
        print('improves without errors',key,any(c>counts[0][0] and not e for c,t,e in counts))


if __name__=='__main__':
    controls()
    main()
