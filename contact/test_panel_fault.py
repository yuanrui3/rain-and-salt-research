"""Second fault check by propagating failed projections and deleting sites."""
from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
import numpy as np
from panel_fault import H,measure,margin,tables


def answers(rows,h):
    return [tuple(tuple(r[128+i+z]-r[127+i+z] for z in range(-h,h+1)) for r in rows)
            for i in range(-16,17)]


def oracle(responses):
    # A panel contained in the agreement set of two unequal words fails.
    # Take the downward closure once, then add one site per fault budget.
    failed=np.zeros(65536,dtype=bool)
    minimum=17
    for a,b in combinations(responses,2):
        if a==b:
            continue
        eq=[i for i in range(16) if a[i]==b[i]]
        minimum=min(minimum,16-len(eq))
        failed[sum(2**i for i in eq)]=True
    for k in range(16):
        z=failed.reshape(-1,2,2**k)
        z[:,0]|=z[:,1]
    result=[]
    for erased in (1,2):
        larger=failed.copy()
        for k in range(16):
            larger.reshape(-1,2,2**k)[:,1]|=failed.reshape(-1,2,2**k)[:,0]
        failed=larger
        valid=np.flatnonzero(~failed)
        if not len(valid):
            result.append(None)
            continue
        sizes=WEIGHTS[valid]
        smallest=int(min(sizes))
        winners=valid[sizes==smallest]
        chosen=min(tuple(i for i in range(16) if int(n)&2**i) for n in winners)
        for dropped in combinations(chosen,erased):
            reduced={tuple(r[j] for j in chosen if j not in dropped) for r in responses}
            assert len(reduced)==len(set(responses))
        result.append((smallest,len(winners),chosen))
    return minimum,*result


WEIGHTS=np.array([i.bit_count() for i in range(65536)])


def validate(root):
    lines=[]
    limits=[]
    def cell(result):
        if not result:
            return '–'
        n,count,indices=result
        return f'{n} / {count} / '+', '.join(map(str,indices))
    for name,bits,fields,rows in tables(root):
        m=(1<<bits)-1
        # Distance to nearest half-code by integer division.
        gaps=[]
        for x,q in zip(fields.flat,(q for row in rows for q in row)):
            a,b=float(x).as_integer_ratio()
            gaps.append(F(abs(2*a*m-(2*q+(-1 if a*m<b*q else 1))*b),2*b*m))
            for sign in (-1,1):
                assert int((F(a,b)+sign*F(1,10**12))*m+F(1,2))==q
        assert min(gaps)==margin(fields,bits)>F(1,10**12)
        limits.append((min(gaps),name,bits))
        for h in H:
            words=answers(rows,h)
            dist,pair,known,unknown=measure(rows,h)
            assert oracle(words)==(dist,known,unknown)
            a,b=(words[i+16] for i in pair)
            diffs=[j for j in range(16) if a[j]!=b[j]]
            assert len(diffs)==dist
            lines.append(f'| {name} | {bits} | {h} | {dist} | {pair} | {cell(known)} | {cell(unknown)} |')
            if name=='neural' and bits==8 and h==0:
                assert pair==(-6,-4) and diffs==[13] and a[13]==(0,) and b[13]==(1,)
                assert not known and not unknown
        print('PASS',name,bits,float(min(gaps)))


    note=Path(__file__).with_name('Fault.md').read_text()
    assert lines==[s for s in note.splitlines() if s.startswith(('| neural','| analytic','| base'))]
    val,method,bits=min(limits)
    assert method=='analytic' and bits==12 and F(6315,10**11)<val<F(6325,10**11)
    assert '6.32 × 10⁻⁸' in note and 'only site 13 differs' in note


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
