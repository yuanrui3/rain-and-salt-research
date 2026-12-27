"""Independent combinatorial, context, concatenation and archive checks."""
from collections import defaultdict
from dataclasses import replace
from itertools import product
from math import comb
from random import Random
from pathlib import Path
from window_summary import pack,Window
from window_rank import rank,decode,size,load_patterns,write,read


def rejected(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("accepted invalid input")


def reference(n):
    # Nonloaded, a single run, then any r>=2.
    # For r>=2 freely distribute n-(2r-1) among lead, tail, suffix, extra
    # loaded ticks and extra in-span unloaded ticks.
    return n+1+comb(n+2,3)+sum(comb(n-2*r+5,4) for r in range(2,(n+1)//2+1))


def exhaustive(n):
    groups = defaultdict(set)
    left = pack(9,'L')
    right = pack(10+n,'CUL')
    for symbols in product('LUC',repeat=n):
        w = pack(10,symbols)
        groups[w].add(''.join('1' if c=='L' else '0' for c in symbols))
    assert len(groups)==size(n)==reference(n)
    assert set(map(rank,groups))==set(range(size(n)))
    distinguish = set()
    for w,patterns in groups.items():
        assert load_patterns(w)==len(patterns)
        code = write(w)
        assert read(10,n,code)==w==decode(10,n,rank(w))
        assert read(0,n,code)==pack(0,witness(w))
        restored = read(10,n,code)
        assert left.append(restored).append(right)==left.append(w.append(right))
        distinguish.add((w.events(10),left.append(w).events(10)))
    assert len(distinguish)==size(n)


def witness(w):
    # Generate one witness from the counters, independently of its rank.
    n = w.stop-w.start
    out = ['U']*(w.clear_from-w.start)+['C']*(w.stop-w.clear_from)
    if w.runs:
        i = w.first-w.start
        for j in range(w.runs-1):
            out[i]='L'
            i+=2
        k = w.loaded-w.runs+1
        out[w.last-w.start-k+1:w.last-w.start+1] = ['L']*k
    assert len(out)==n
    return ''.join(out)


def examples():
    for n in range(1,10):
        exhaustive(n)
    rng = Random(1507)
    for n in (*range(1,65),100,1000,4000,2**32):
        total = size(n)
        if n<=4000:
            assert total==reference(n)
        for i in [0,n,n+1,total-1]+[rng.randrange(total) for _ in range(30)]:
            w = decode(4,n,i)
            assert rank(w)==i and read(4,n,write(w))==w
            if n<=4000:
                assert w==pack(4,witness(w))
        rejected(decode,4,n,total)
        rejected(read,4,n,write(w)+b'0')
        rejected(read,4,n,write(w)[:-1])
    rejected(size,0)
    rejected(read,0,1,b'\x03')
    rejected(decode,0,16,True)
    rejected(decode,0,16,-1)
    w=pack(0,'ULLULLCC')
    for change in (dict(first=None),dict(runs=1),dict(loaded=5),dict(last=8),
                   dict(clear_from=5),dict(runs=0),dict(loaded=False),dict(stop=0)):
        rejected(rank,replace(w,**change))
    rejected(rank,replace(pack(0,'CCC'),last=2))


def pilot():
    # Published counts only. No private interval placements are needed.
    rows = [s.split('|')[1:-1] for s in Path(__file__).with_name('WindowResults.md').read_text().splitlines()
            if s.startswith('| Hit |')]
    assert len(rows)==2
    assert {int(row[1]) for row in rows}=={2,8}
    events, = {tuple(map(int,row[3:])) for row in rows}
    first,last,m,interruptions,clear = events
    assert clear>1500
    assert 'through tick 3999' in Path(__file__).with_name('PilotResults.md').read_text()
    w = Window(0,4000,first,last,m,interruptions+1,clear)
    assert w.events(1500)==(554,1499,843,103,1507)
    assert size(4000)==4269342674005401
    assert rank(w)==382016734688739 and write(w).hex()=='015b7133c4f5e3'
    assert read(0,4000,write(w))==w
    assert load_patterns(w)==comb(842,103)
    assert 2**446<load_patterns(w)<2**447
    assert 2**51<size(4000)<2**52


if __name__=='__main__':
    examples()
    pilot()
    print('PASS all 29,523 nonempty strings through nine ticks, distinguishing contexts, 68 length classes and pilot arithmetic')
