"""Use attainable code sets instead of just their nominal templates."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
from ring_decode import make,quant,category,minimum,volume


def point(x):
    return tuple((v,v) for v in x)


def clip(box,y,r):
    return tuple((max(a,c-r),min(b,d+r)) for (a,b),(c,d) in zip(box,y,strict=True))


def distance(x,y):
    return max(max(a-v,v-b,0) for v,(a,b) in zip(x,y,strict=True))


def spread(box,y):
    return max(max(c-a,b-d,0) for (a,b),(c,d) in zip(box,y,strict=True))


def gap(x,own,opp):
    return min(distance(x,y) for y in opp)-min(distance(x,y) for y in own)


def outside(box,own,r):
    if not volume(box):
        return 0
    if r<0:
        return volume(box)
    total = 0
    for mask in range(1<<len(own)):
        inside = box
        for j,y in enumerate(own):
            if mask>>j&1:
                inside = clip(inside,y,r)
        total += (-1)**mask.bit_count()*volume(inside)
    assert 0<=total<=volume(box)
    return total


def uncovered(box,own,r):
    # Intersect with one side of the complement of each expanded box.
    # Retain one witness, stopping once every constraint is avoided.
    if not own or r<0:
        return tuple(a for a,b in box)
    first = own[0]
    if not volume(clip(box,first,r)):
        return uncovered(box,own[1:],r)
    if spread(box,first)<=r:
        return None
    for i,((a,b),(c,d)) in enumerate(zip(box,first)):
        for x,y in ((a,min(b,c-r-1)),(max(a,d+r+1),b)):
            if x<=y:
                witness = uncovered(box[:i]+((x,y),)+box[i+1:],own[1:],r)
                if witness is not None:
                    return witness
    return None


def worst(box,own,opp):
    top = min(spread(box,z) for z in opp)
    best = top+1
    for r in range(top+1):
        for y in opp:
            sub = clip(box,y,r)
            if not volume(sub):
                continue
            for t in range(min(spread(sub,z) for z in own),-1,-1):
                if r-t>=best:
                    break
                x = uncovered(sub,own,t-1)
                if x is not None:
                    best = gap(x,own,opp)
                    assert best<=r-t
                    break
    # Independently, a gap <= m requires entry into some opposing
    # radius r and escape from every own box expanded by r-m-1.
    def possible(m):
        return any(outside(clip(box,z,r),own,r-m-1)
                   for r in range(1+top) for z in opp)
    assert possible(best) and not possible(best-1)
    return best


def controls():
    cases = [((0,0),),((2,2),),((0,1),),((1,2),),((0,2),)]
    observed = set()
    for a,b,c,d in product(cases,repeat=4):
        actual,own,opp = a+b,[c+d,d+c],[a+c,b+d]
        allx = list(product(*(range(lo,hi+1) for lo,hi in actual)))
        exact = min(gap(x,own,opp) for x in allx)
        observed.add(category(exact))
        assert worst(actual,own,opp)==exact
        assert outside(actual,own,0)==sum(min(distance(x,y) for y in own)>0 for x in allx)
    assert observed=={0,1,2}
    assert outside(cases[-1],[cases[2],cases[3]],0)==0
    assert all(spread(cases[-1],x)>0 for x in cases[2:4])
    u,v = [(0,),(4,)],[(2,)]
    assert worst(((0,4),),list(map(point,u)),list(map(point,v)))==minimum(((0,4),),u,v)[0]


def inspect(i,panel,n):
    data = {(h,s,m):make(panel[h,2*s+m,:,:n]) for h,s,m in product(range(2),range(3),range(2))}
    for (h,s,m),(center,box,intervals) in data.items():
        both = [data[h,j,f][1] for j,f in product(range(3),range(2))]
        assert box in both and not outside(box,both,0)
        for bank in range(2):
            own,opp = [[data[t,j,bank][1] for j in range(3)] for t in (h,1-h)]
            value = worst(box,own,opp)
            nom = gap(center,own,opp)
            covered = outside(box,own,0)==0
            direct = spread(box,own[s])==0
            assert value<=nom and (not direct or covered)
            if m==bank:
                assert direct and value>0
            reduced = None
            if n==5:
                fixed = tuple(bounds if j%5==4 else (v,v)
                              for j,(bounds,v) in enumerate(zip(box,center)))
                a,b = [[data[t,j,bank][0] for j in range(3)] for t in (h,1-h)]
                reduced = minimum(fixed,a,b)[0]
                if (i,h,s,m,bank)==(1,0,1,0,0):
                    score,x = minimum(box,a,b)
                    assert score==-1
                    for c,(l,u) in zip(x,intervals):
                        v = max(l,F(2*c-1,510))
                        assert l<=v<=u and quant(v)==c
                    for size in (4,5):
                        distances = [max(abs(p-q) for k,(p,q) in enumerate(zip(x,z)) if k%5<size)
                                     for z in a+b]
                        print('witness',size,'own then opposing',*distances)
                    best = min(a,key=lambda z:distance(x,point(z)))
                    j = max(range(len(x)),key=lambda k:abs(x[k]-best[k]))
                    print('max UV lamp reading nominal template bounds',*divmod(j,5),
                          x[j],center[j],best[j],*box[j])
                    print('witness codes',*x)
                    print('nominal codes',*center)
                    print('changed original vertical',*[sum(v!=w for j,(v,w) in enumerate(zip(x,center))
                          if (j%5==4)==vertical) for vertical in (False,True)])
            yield (m,bank),(i,h,s),(nom,value,covered,direct,reduced)


def main():
    from ring_phase import build
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    for n in (4,5):
        groups = {(m,b):{} for m,b in product(range(2),repeat=2)}
        for i,panel in enumerate(data):
            for g,k,v in inspect(i,panel,n):
                groups[g][k] = v
        print('lamps actual bank nominal_C_T_W worst_C_T_W all_correct_instances min union schedule combined')
        for (m,b),items in groups.items():
            assert len(items)==96
            safe = sum(all(v[1]>0 for key,v in items.items() if key[0]==i) for i in range(16))
            vals = list(items.values())
            counts = [sum(category(v[k])==j for v in vals) for k,j in product(range(2),range(3))]
            print(n,'RN'[m],'RN'[b],*counts,safe,min(v[1] for v in vals),
                  sum(v[2] for v in vals),sum(v[3] for v in vals),len(items))
            if n==5:
                print('point vertical only','RN'[m],'RN'[b],
                      *[sum(category(v[4])==j for v in vals) for j in range(3)])


if __name__=='__main__':
    controls()
    main()
