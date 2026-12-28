"""Reconcile published counts by geometry. Reads short tables, no replay."""
from dataclasses import dataclass, replace
from fractions import Fraction
from math import isqrt
from pathlib import Path

@dataclass(frozen=True)
class Mask:
    contrast: tuple
    tick: int
    unit: str
    predicate: str
    sites: frozenset

def require_match(expected, candidate):
    if expected != candidate:
        raise ValueError("site membership or measurement definition differs")

def unique(rows, t, width):
    result, = [r for r in rows if len(r)==width and r[0]==str(t)]
    return result

def read(root, name):
    return [s.split() for s in (root/name).read_text().splitlines()]

def avg_mm(offsets, sites):
    if not sites:
        return None
    return Fraction(sum(offsets.get(p,0) for p in sites),16*len(sites))

def check(root):
    if not __debug__:
        raise SystemExit("Enable assertions")
    omission = read(root,'contact/results.txt')[:11]
    order = read(root,'footprint/foot-boundary.txt')
    actions = read(root,'article/reader-action.txt')
    grid = frozenset((x,y) for x in range(-8,9) for y in range(-6,7))
    # Ellipse row radii follow from 4x² + 9y² <= 144.
    radii = [isqrt(144-9*y*y)//2 for y in range(5)]
    assert radii == [6,5,5,3,0]
    stamp = frozenset((x,y) for x,y in grid if abs(y)<=4 and abs(x)<=radii[abs(y)])
    washed = frozenset(p for p in grid if p[0]<=0)
    initial = frozenset(p for p in grid if p[1]>=0)
    # No stamp, ten seconds. Only unwashed positive starting levels survive.
    early = initial - washed
    # Stamp first, twelve seconds. Washed sites that started bare have cleared.
    late = stamp - (washed-initial)
    changed = stamp & washed
    assert len(grid)==221 and len(stamp)==73 and len(changed)==41
    assert (len(early),len(late),len(early & late),len(early | late),len(early ^ late))==(56,56,19,93,74)
    assert not early & changed and len(late & changed)==24
    for t,both_omitted,both_order,effect in [(10,early,early|stamp,stamp),(12,frozenset(),late,late)]:
        oc = unique(omission,t,9)
        od = unique(order,t,11)
        ac = unique(actions,t,5)
        assert tuple(map(int,oc[3:7]))==(len(effect),len(both_omitted),len(effect-both_omitted),len(grid-(both_omitted|effect)))
        assert tuple(map(int,od[2:8]))==(len(changed),len(both_order),len(changed-both_order),0,len(grid-(changed|both_order)),len(changed&both_order))
        assert tuple(map(int,ac[1:]))==(len(both_order),len(effect),len(both_order&effect),len(changed&effect))
    # All changed sites have a four-unit order difference at twelve seconds.
    delta = dict.fromkeys(changed,4)
    assert avg_mm(delta,late)==Fraction(3,28)
    assert avg_mm(delta,early)==0 and avg_mm(delta,frozenset()) is None
    assert abs(avg_mm(delta,grid)-Fraction(unique(order,12,11)[1]))<=Fraction(1,2*10**8)
    key = Mask(('wash-first','stamp-first'),12,'s','both positive',late)
    require_match(key,replace(key,sites=frozenset(reversed(sorted(late)))))
    for bad in (replace(key,sites=early),replace(key,tick=10),replace(key,unit='ms'),
                replace(key,contrast=key.contrast[::-1]),replace(key,predicate='unequal depths'),
                Mask(('stamp-first','omit-stamp'),12,'s','unequal depths',late)):
        try:
            require_match(key,bad)
        except ValueError:
            continue
        raise AssertionError("accepted incompatible measurement")
    return (len(early & late),len(early | late),len(early ^ late),avg_mm(delta,late))

if __name__=='__main__':
    print('intersection union symmetric_difference order_mm',*check(Path(__file__).resolve().parents[1]))
