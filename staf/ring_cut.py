"""Gain-ratio infimum from slabs of constant feasible codes."""
from fractions import Fraction as F
from itertools import product
from heapq import heappush,heappop
from pathlib import Path
import runpy

LO,HI = F(19,20),F(21,20)
L,U = F(99,100),F(101,100)
ONE = F(1)
ZERO = F(0)
# Sort unattainable ties after attained ones. No physical ratio can reach 2.
NEVER = (F(2),True)
SAME = (ONE,False)


def partition(a,m):
    """At each gain breakpoint, record every new lower or upper code."""
    events = {LO:[],HI:[]}
    for i,x in enumerate(a):
        assert x>0 and HI*x*U<1
        for upper,slope in enumerate((x*L*m,x*U*m)):
            first = int(LO*slope+F(1,2))
            last = int(HI*slope+F(1,2))
            events[LO].append((i,upper,first))
            for c in range(first+1,last+1):
                g = F(2*c-1,2)/slope
                assert LO<g<=HI
                events.setdefault(g,[]).append((i,upper,c))
    return sorted(events.items())


def slabs(events,b,m):
    """Each slab of g leaves a single interval for h, possibly empty."""
    assert min(b)>0 and max(b)*HI*U<1
    # Intersect h >= (min_code_g - 1/2)/(mUb) and
    # h < (max_code_g + 1/2)/(mLb) for every reading.
    width = [(1/(2*m*U*x),1/(2*m*L*x)) for x in b]
    lower = LO
    high = [ZERO]*len(b)
    heap = []
    best = NEVER
    for j,(start,updates) in enumerate(events):
        for i,upper,c in updates:
            if upper:
                high[i] = (2*c+1)*width[i][1]
                heappush(heap,(high[i],i))
            else:
                lower = max(lower,(2*c-1)*width[i][0])
        if lower>HI:
            break
        while heap[0][0]!=high[heap[0][1]]:
            heappop(heap)
        edge = heap[0][0]
        if lower>=edge:
            continue
        # All slabs are left-closed and right-open except the last singleton.
        if start>=edge:
            best = min(best,(start/edge,True))
        elif start<HI and events[j+1][0]<=lower:
            best = min(best,(lower/events[j+1][0],True))
        else:
            return SAME
    return best


def enumerate_codes(a,b,m):
    """Small oracle by projecting the common output tuple onto each gain."""
    def span(p,cs):
        low = max([LO]+[F(2*c-1,2*m)/(x*U) for c,x in zip(cs,p)])
        end = min(F(2*c+1,2*m)/(x*L) for c,x in zip(cs,p))
        return low,end
    result = NEVER
    for codes in product(range(m+1),repeat=len(a)):
        g,s = span(a,codes)
        h,t = span(b,codes)
        if max(g,h)>HI or g>=s or h>=t:
            continue
        if max(g,h)<min(s,t):
            return SAME
        result = min(result,(max(g/t,h/s),True))
    return result


def controls():
    p,q = F(1,4),F(3,4)
    x,y = F(1,2)/U,F(1,2)/L
    assert slabs(partition([x/HI],1),[q],1)==SAME
    assert slabs(partition([x,p],1),[q,y],1)==(ONE,True)
    assert slabs(partition([p],1),[q],1)==NEVER
    tiny = (p,q,x,y,x/HI,y/LO)
    for u,v,levels in product(tiny,tiny,(1,2,3,4,5,7)):
        for a,b in [([u],[v]),([u,u],[v,v]),([u,p],[q,v]),([u,v],[v,u])]:
            ref = enumerate_codes(a,b,levels)
            assert slabs(partition(a,levels),b,levels)==ref
            assert slabs(partition(b,levels),a,levels)==ref


def show(cut):
    value,opened = cut
    if cut==NEVER:
        return 'never'
    return ('>' if opened else '>=')+str(value)


def main():
    from ring_phase import build
    from ring_ratio import ALL,solve
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    old = {}
    print('lamps instance first_pair ties threshold exact')
    for n in (4,5):
        cuts = {}
        minima = []
        for i,panel in enumerate(data):
            a,b = [[tuple(map(F,row[:,:n].ravel().tolist())) for row in family]
                   for family in panel]
            for j,x in enumerate(a):
                events = partition(x,255)
                for k,y in enumerate(b):
                    cut = slabs(events,y,255)
                    cuts[i,j,k] = cut
                    if n==5:
                        assert cut>=old[i,j,k]
                    ratios = set(ALL)
                    if cut!=NEVER:
                        assert ONE<=cut[0]<=HI/LO
                        ratios.update([cut[0],min(HI/LO,cut[0]+F(1,10**20))])
                    for r in sorted(ratios):
                        assert solve(x,y,255,r)==(cut<=(r,False)),(i,j,k,n,r,cut)
            group = {key:v for key,v in cuts.items() if key[0]==i}
            winner = min(group,key=group.get)
            t = group[winner]
            minima.append(t)
            print(n,i,'%d/%d'%winner[1:],list(group.values()).count(t),
                  'NA' if t==NEVER else '%.10f'%t[0],show(t))
        assert len(cuts)==576
        print(n,'attained open never',sum(not x[1] for x in cuts.values()),
              sum(x[1] and x!=NEVER for x in cuts.values()),list(cuts.values()).count(NEVER))
        print(n,'range',show(min(minima)),show(max(minima)))
        if n==5:
            print('strict improvements',sum(x>y for x,y in zip(minima,prior)))
        old,prior = cuts,minima


if __name__=='__main__':
    controls()
    main()
