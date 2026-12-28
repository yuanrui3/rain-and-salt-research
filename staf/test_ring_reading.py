"""Tie the registered-site limitation and material swaps to all three tables."""
from pathlib import Path
from itertools import product


def verify(paper,sites,local,swap):
    p, = [s for s in paper.split('\n\n') if s.startswith('The band calculation')]
    keys = list(product(('one','four','continuous'),('AB','BA')))
    a = [r.split() for r in sites.splitlines()[1:-1]]
    b = [r.split() for r in local.splitlines()[1:]]
    for key,x,y in zip(keys,a,b,strict=True):
        assert tuple(x[:2])==key==tuple(y[:2])
        assert x[2:4]==['16','0'] and x[4:7]==x[7:10]
        assert y[2:6]==['0']*4 and float(y[7])==0 and float(y[8])>0 and y[-1]=='-'
    raw = [r.split() for r in swap.splitlines()[2:]]
    assert [r[0] for r in raw]==['RR/NN','RN/NR','RR/RN','NR/NN','RR/NR','RN/NN']
    n = sum(int(x[2]) for x in a)
    assert [int(r[7]) for r in raw]==[0,16,n,n,0,0]
    for r in raw:
        low,inside,high,tie = map(int,r[1:5])
        assert low+inside+high==n and tie==0 and low+high==int(r[7])
    values = [float(x[5])*100 for x in a]
    assert f'{min(values):.5f}% to {max(values):.5f}%' in p
    for term in ('staf/RingSites.md','staf/RingLocal.md','staf/RingSwap.md',
                 f'none of the {n} comparisons','16 UVs','six panels','training phase',
                 f'all {n} comparisons','only roughness','only the normal','16 increases',
                 'independent samples'):
        assert term in p


if __name__=='__main__':
    here = Path(__file__).resolve().parent
    inputs = [(here/f'ring-{name}.txt').read_text() for name in ('sites','local','swap')]
    paper = (here.parent/'PAPER.md').read_text()
    verify(paper,*inputs)
    for before,after in [('16 increases','zero increases'),('0.05274%','0.5274%'),
                         ('training phase','unseen phase')]:
        try:
            verify(paper.replace(before,after),*inputs)
        except AssertionError:
            continue
        raise AssertionError('accepted a changed statement')
