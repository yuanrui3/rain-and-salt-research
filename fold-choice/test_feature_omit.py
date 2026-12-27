"""Reconstruct sign tables and unions from the sparse omission log."""
from pathlib import Path
from decimal import Decimal
from itertools import product


def audit(root):
    raw=(root/'feature-draw.txt').read_text().splitlines()
    names=raw[0].split()[2:7]
    cells=list(product(range(18024,18040),range(4)))
    signs={}
    for row,cell in zip(raw[1:65],cells,strict=True):
        s,k,*values=row.split()
        assert cell==(int(s),int(k))
        for name,v in zip(names,values[:5],strict=True):
            assert abs(Decimal(v))>Decimal('1.001e-9')
            signs[cell,name]=1 if Decimal(v)>0 else -1
    data=iter((root/'feature-omit.txt').read_text().splitlines())
    assert next(data)=='seed partition metric initial reversing_ids tied_ids'
    reversals={name:set() for name in names}
    ties={name:set() for name in names}
    seen=set()
    for row in data:
        if row.startswith('metric '):
            break
        s,k,name,initial,flip,tie=row.split()
        cell=int(s),int(k)
        assert signs[cell,name]==int(initial) and (cell,name) not in seen
        seen.add((cell,name))
        assert (flip,tie)!=('-','-')
        for value,store in [(flip,reversals),(tie,ties)]:
            if value!='-':
                ids=list(map(int,value.split(',')))
                assert ids==sorted(set(ids)) and 0<=ids[0]<=ids[-1]<164
                store[name].update((cell,i) for i in ids)
        assert not reversals[name]&ties[name]
    for name in names+['byte_union','continuous_union']:
        counts=[]
        for store in [reversals,ties]:
            keys=[name] if name in names else [x for x in names if x.startswith(name.split('_')[0])]
            a=set().union(*(store[x] for x in keys))
            counts.extend([len({c for c,i in a}),len(a),len({i for c,i in a})])
        assert next(data).split()==[name,*map(str,counts)]
    assert next(data)=='initial_joint never sometimes always'
    buckets=[[0]*3 for _ in range(2)]
    for cell in cells:
        allowed=set(range(164))
        initial=True
        for name,target in zip(names[:3],[-1,1,1],strict=True):
            flips={j for c,j in reversals[name] if c==cell}
            allowed-={j for c,j in ties[name] if c==cell}
            if signs[cell,name]==target:
                allowed-=flips
            else:
                initial=False
                allowed&=flips
        buckets[int(initial)][0 if not allowed else 2 if len(allowed)==164 else 1]+=1
    assert list(data)==[' '.join(map(str,[i,*r])) for i,r in enumerate(buckets)]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
