"""Check every weather rule using separately regrouped drift values."""
from itertools import combinations,product
import numpy as np
from group_sites import categories,scores,PANEL


def validate(details,events):
    groups=categories(events)
    (x,u),(y,v)=[details[m,'continuous','normal'] for m in ('main','both')]
    expected=[(751,0,7025),(0,0,36),(5181488,0,55284688)]
    assert [list(map(len,g)) for g in groups]==[[38,33,43,25,25],[83,81],[18,20,17,16,22,21,8,17,18,7]]
    from pathlib import Path
    text=Path(__file__).with_name('GroupSites.md').read_text().splitlines()
    for label,g,want in zip(('Duration','Cold','Joint'),groups,expected):
        count,low,high=scores(x,y,g)
        assert f'| {label} | {count[0]} | {count[1]} | {count[2]} |' in text
        options=list(combinations(PANEL,5))
        costs=np.array([[v[ids][:,s].sum()-u[ids][:,s].sum() for s in options] for ids in g])/820
        total=np.zeros(3,dtype=np.int64)
        # Direct enumeration for up to five groups. For ten, add each
        # prefix to all suffixes and count every sign without sorting.
        tail=np.array(list(map(sum,product(*costs[-5:]))))
        margin=np.inf
        for first in product(*costs[:-5]):
            diff=sum(first)+tail
            margin=min(margin,np.abs(diff).min())
            total+=np.array([(diff<0).sum(),(diff==0).sum(),(diff>0).sum()])
        assert tuple(total)==count==want
        for (energy,rms,omit),reduce in [(low,np.argmin),(high,np.argmax)]:
            kind='Min' if reduce is np.argmin else 'Max'
            sites=' '.join(map(str,omit))
            assert f'| {label} | {kind} | {energy:.6e} | {rms*1e6:.6f} | {sites} |' in text
            chosen=reduce(costs,axis=1)
            assert [PANEL[::-1][j] for j in chosen]==omit
            assert abs(costs[np.arange(len(g)),chosen].sum()-energy)<1e-20
            a,b=[np.sqrt(sum(m[ids][:,options[k]].sum() for ids,k in zip(g,chosen))/820) for m in (u,v)]
            assert abs(b-a-rms)<1e-15 and abs(rms)>1e-9
        print('PASS',count,'closest mean-square difference',margin)
