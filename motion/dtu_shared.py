"""Two sites, two individually plausible orders and one shared response curve."""
from itertools import product
from dtu_order import LAMPS,census


def desired(sequence,higher):
    order = []
    for p in sequence:
        hi = 0 if p in higher else 1
        order.extend(((1-hi,p),(hi,p)))
    return {key:i for i,key in enumerate(order,1)}


def increasing(x,y):
    # Ordered knots define a strictly increasing piecewise linear map.
    pairs = sorted((v,y[k]) for k,v in x.items())
    return all(a<c and b<d for (a,b),(c,d) in zip(pairs,pairs[1:]))


def experiment():
    _,witness = census()
    for seq,bands in sorted(witness.items()):
        x = {(site,p):sum(10*bands[j] for j in lamps)
             for p,lamps in LAMPS.items() for site in (0,1)}
        for flags in product((False,True),repeat=3):
            hi = {1,6}|{j for j,f in zip((3,4,5),flags) if f}
            for high in (hi,set(LAMPS)-hi):
                ranks = desired(seq,high)
                assert sorted(ranks.values())==list(range(1,15))
                for site in (0,1):
                    assert increasing({k:v for k,v in x.items() if k[0]==site},ranks)
                signs = [ranks[0,p]-ranks[1,p] for p in (1,6,2,7)]
                assert signs in ([1,1,-1,-1],[-1,-1,1,1])
                yield 'incompatible',seq,ranks,x
        for high_site in (0,1):
            z = {k:v+len(LAMPS[k[1]])*int(k[0]==high_site) for k,v in x.items()}
            ranks = desired(seq,set(LAMPS) if high_site==0 else set())
            assert increasing(z,ranks)
            yield 'compatible',seq,ranks,z


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from collections import Counter
    print(dict(Counter(row[0] for row in experiment())))
