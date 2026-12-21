"""Quantify how much measurement error a fixed-label constraint permits."""
from fractions import Fraction as F
from pathlib import Path
from margin import index,optimum,unrestricted,precision,holds
from margin_check import verify,minimum_cuts
from changes_score import metrics
from stable_score import load,ROOT

HERE = Path(__file__).resolve().parent
RADIUS = F(1,2**17)


def run(nights,prior):
    levels,gaps = index(nights)
    _,_,_,_,_,_,indices = next(r.split() for r in prior if r.startswith('31 '))
    path = tuple(map(int,indices.split(',')))
    assert metrics(nights,levels,path)[:3]==(30,2,2)
    previous = min(gaps[i-1] for i in path)
    # Earlier cuts sit directly on their upper reading.
    assert all(levels[i]>0 for i in path)
    assert holds(levels,path,previous/4) and not holds(levels,path,previous/2)
    yield 'fixed 0'
    yield f'recentered {previous/2} {precision(previous)}'
    last = previous
    for label,limit in (('primary',2),('any_changes',2*len(nights))):
        answer = optimum(nights,31,limit)
        verify(nights,31,limit,answer)
        g,(changes,cuts),boundary = answer
        assert last<=g and changes==metrics(nights,levels,cuts)[1]
        last = g
        b = precision(g)
        assert holds(levels,cuts,F(1,2**(b+1)))
        assert not holds(levels,cuts,F(1,2**b))
        assert not holds(levels,cuts,g/2)
        assert holds(levels,cuts,RADIUS)==(RADIUS<g/2)
        endpoint = 'infeasible' if boundary is None else str(boundary[0])
        yield f'{label} {g/2} {b} {int(RADIUS<g/2)} {changes} {len(cuts)} {endpoint} '+','.join(map(str,cuts))
    g = unrestricted(nights)
    assert last<=g and minimum_cuts(nights,g,False) is not None
    assert minimum_cuts(nights,g,True) is None
    yield f'unlimited {g/2} {precision(g)}'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(*run(load(ROOT,512)[0],(HERE/'changes.txt').read_text().splitlines()),sep='\n')
