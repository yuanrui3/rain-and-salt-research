"""Check every placement by swapping branch normals before computing contrasts."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
import numpy as np
import edge_code as ec
from test_edge_code import read
from test_trace import fields
from trace import inputs, contact
from audit_rank import load_results
from swap import compute,report

HERE = Path(__file__).resolve().parent
COMPARISONS = (('Split','Direct'), ('Split','Cosine'), ('Cosine','Direct'))


def candidates():
    def signature(i):
        x,y = contact.ref.POINTS[i]
        return tuple(contact.ref.thickness(x,y,t,on) for t in contact.TIMES for on in (False,True))
    traces = list(map(signature,range(221)))
    groups = []
    for i in range(221):
        x,y = divmod(i,13)
        groups.append((x//2,y//2,min(x,1,16-x),min(y,1,12-y),
                       x==0,y==0,traces[i]))
    positions,changed = [],[]
    for i,j in combinations(range(221),2):
        a,b = contact.ref.POINTS[i],contact.ref.POINTS[j]
        if groups[i]!=groups[j] or sum(abs(x-y) for x,y in zip(a,b))!=1:
            continue
        positions.append((i,j))
        if traces[i][::2]!=traces[i][1::2]:
            changed.append((i,j))
    return positions,changed


def evaluate(normal,pairs,direction):
    # Row zero keeps every site in its place.
    take = np.tile(np.arange(221),(1+len(pairs),1))
    for k,(i,j) in enumerate(pairs,1):
        take[k,i],take[k,j] = j,i
    branch = normal[:,take,:]
    slope = -branch[:,:,:,:2]/branch[:,:,:,2:]
    contrast = slope[1]-slope[0]
    coords = [(i,d) for d in (0,1) for i in range(221)
              if divmod(i,13)[d] != (0 if direction=='in' else (16,12)[d])]
    index,component = zip(*coords)
    target = contrast[:,index,component]
    e,_ = fields(normal,direction=='in')
    assert target.shape==(len(pairs)+1,412)
    np.testing.assert_array_equal(e,target[0])
    scores = {}
    for name in ('Split','Cosine','Direct'):
        estimate = ec.basis(name) @ read(ec.encode(name,e),name)
        scores[name] = np.mean((estimate-target)**2,axis=1)
    return scores


def signed(x):
    return int(x>1e-15)-int(x< -1e-15)


def tally(x):
    bins = Counter(signed(v) for v in x[1:])
    ref = signed(x[0])
    return (bins[-ref],bins[0],0) if ref else (0,0,len(x)-1-bins[0])


def validate():
    pairs,changed = candidates()
    reported,affected,data = compute()
    assert pairs==reported and changed==affected
    assert pairs and len(pairs)==len(set(pairs))
    marginal = load_results((HERE/'rank.txt').read_text())
    check = {}
    for time,mat,n in inputs():
        for direction in ('out','in'):
            scores = evaluate(n,pairs,direction)
            for a,b in COMPARISONS:
                key = (time,mat,direction,a,b)
                ref,swaps = data[key]
                values = scores[a]-scores[b]
                np.testing.assert_allclose(values,np.r_[ref,swaps],atol=1e-17,rtol=0.)
                assert list(map(signed,values))==list(map(signed,np.r_[ref,swaps]))
                base,lo,hi,_ = marginal[time,mat,direction,2,a,b][0]
                assert abs(ref-base)<1e-17
                assert lo-1e-17<=min(values)<=max(values)<=hi+1e-17
                for i,pair in enumerate(pairs,1):
                    if pair not in changed:
                        assert values[i] == values[0]
                check[key] = values
    assert len(check)==len(data)==162
    buf = StringIO()
    with redirect_stdout(buf):
        report(reported,affected,data)
    rows = iter(buf.getvalue().splitlines())
    assert next(rows)==f'eligible {len(pairs)} affected {len(changed)}'
    assert next(rows).endswith('new_ties broken_ties')
    for key,values in check.items():
        row = next(rows).split()
        assert row[:5]==list(map(str,key))
        np.testing.assert_allclose(list(map(float,row[5:8])),
                                   [values[0],min(values[1:]),max(values[1:])],rtol=0.,atol=1e-17)
        assert tuple(map(int,row[8:])) == tally(values)
    ids = [k for k in range(1,len(pairs)+1)
           if all(signed(check[12,'analytic','out','Split',b][k])==1 for b in ('Direct','Cosine'))]
    assert next(rows)==f'simultaneous {len(ids)}'
    if ids:
        k = ids[0]
        first = [f'{i//13},{i%13}' for i in pairs[k-1]]
        assert next(rows).split()==['first',*first]
        assert next(rows).endswith('split_direct split_cosine')
        for t in (12,8):
            for mat in ('analytic','table','neural'):
                for d in ('out','in'):
                    row = next(rows).split()
                    assert row[:3]==[str(t),mat,d]
                    np.testing.assert_allclose(list(map(float,row[3:])),
                      [check[t,mat,d,'Split',b][k] for b in ('Direct','Cosine')],rtol=0.,atol=1e-17)
    assert list(rows)==[]
    print('PASS',len(check)*len(pairs),'placement scores, marginal ranges, unaffected controls and joint decision')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    validate()
