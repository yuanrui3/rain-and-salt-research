"""Check the distance geometrically and verify the retrospective text."""
from itertools import product,permutations
from mixture import Q,HERE,nearest,margins,summaries,threshold


def geometric(cost):
    # A zero-margin segment. L1 is affine between crossings of p_i=1/3.
    # Enumerate all segment endpoints and kinks, without ordering the costs.
    third = Q(1,3)
    candidates = []
    for i,j,k in permutations(range(3)):
        if j>k or cost[j]==cost[k]:
            continue
        for x in [Q(0),third]:
            y = (-x*cost[i]-(1-x)*cost[k])/(cost[j]-cost[k])
            z = 1-x-y
            if min(y,z)>=0:
                assert x*cost[i]+y*cost[j]+z*cost[k]==0
                candidates.append(sum(abs(p-third) for p in (x,y,z))/2)
    return min(candidates)


count = 0
for a,b,c in product(range(-6,0),range(1,18),range(2,20)):
    if b>=c:
        continue
    pairs = [(Q(v),Q(v)) for v in (a,b,c)]
    if b+2*a<=0:
        try:
            nearest(*pairs)
        except ValueError:
            continue
        raise AssertionError('Second leg is unnecessary')
    assert nearest(*pairs)==(geometric((a,b,c)),)*2
    count += 1
assert count>100

text = (HERE/'Results.md').read_text()
prior = (HERE.parent/'return-risk/Results.md').read_text()
doc = (HERE/'Mixture.md').read_text()
for j,(label,results) in enumerate(zip(['Normal chord','Roughness'],summaries(text,prior),strict=True)):
    intervals = margins(text,prior,not j)
    tv = [geometric(x) for x in product(*intervals)]
    assert results[-1]==(min(tv),max(tv))
    bounds = [('61.522','61.524'),('61.524','61.526')][j]
    assert Q(bounds[0])<100*min(tv)<=100*max(tv)<Q(bounds[1])
    assert '['+', '.join(bounds)+']' in doc
    line, = [s for s in doc.splitlines() if s.startswith('| '+label+' |')]
    parts = line.split('|')[2:-1]
    for token,(lo,hi) in zip(parts,results,strict=True):
        printed = token.strip().removesuffix('%')
        half = Q(1,2*10**len(printed.split('.')[1]))
        assert Q(printed)-half<100*lo<=100*hi<Q(printed)+half
    for a,b,c in product(*intervals):
        assert (9884*a+58*(b+c)>0)==bool(j)
        for rem,(lo,hi) in zip([b,c,(b+c)/2],results[:3]):
            assert lo*a+(1-lo)*rem>=0>=hi*a+(1-hi)*rem
assert '98.84%' in doc and '0.58%' in doc
print('PASS',count,'synthetic tie distances, two channels, all uncertainty corners and mixed signs')
