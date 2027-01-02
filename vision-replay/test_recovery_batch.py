"""Same local keys in three invented recordings, with a separate event inventory."""
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from component import Segment
from recovery_batch import Packet, Window, batch
from recovery_words import tally
from test_label_join import PLAN, MS, S, trial, annotate, reject
from test_review_score import sheet, T


def example():
    keys, _ = trial(0,54)
    captures = tuple(annotate(i)[0] for i in (40,60,80,100,120))
    windows, packets = [], []
    for i, (source,group) in enumerate((('x','g'),('y','g'),('z','h'))):
        block = Segment(group,source,PLAN,keys)
        windows.append(Window(block,T-1,T,9*S,(4*MS,0)))
        images = tuple(replace(c,source=source) for c in captures)
        p,q,a,b = sheet(keys,images,'aabaa' if i==2 else 'aaaaa')
        if i==1:
            a,b = b,a
        left, right = (tuple((group,source,k,v) for k,v in rows) for rows in (a,b))
        packets.append(Packet(source,PLAN.segment,p,q,left,right))
    return tuple(windows),tuple(packets)


def main():
    windows, packets = example()
    events, groups = original = batch(windows,packets)
    items = tuple(row[2] for row in events)
    assert tuple(row[0] for row in events) == windows
    assert tuple(v.words for v in items) == (('10','01'),('01','10'),None)
    assert groups['g'] == (2,{(2,'10','01'):1,(2,'01','10'):1},{})
    assert groups['h'] == (1,{},{('unlabeled',):1})
    assert 'blade_overlap' in events[2][1][2][1].flags
    counts = Counter()
    for indices in product(range(3),repeat=3):
        order = tuple(packets[i] for i in indices)
        n, cells, reasons = tally(items[i] for i in indices)
        assert n == 3 == sum(cells.values())+sum(reasons.values())
        match = sum(cells.values()) == 2
        distinct = len(set(indices)) == 3
        counts[(distinct,match)] += 1
        if distinct:
            assert batch(windows,iter(order)) == original
        else:
            reject(batch,windows,order)
    assert counts == {(True,True):6,(False,True):6,(False,False):15}
    print('PASS 27 sequences, 12 retain coverage, 6 retain the sealed roster')
    x,y,z = packets
    reject(batch,windows,(x,y))
    reject(batch,windows,(x,replace(y,candidate=x.candidate),z))
    reject(batch,windows,(x,replace(y,second=x.second),z))
    reject(batch,windows,(x,y,replace(z,comparator=z.comparator[:-1])))
    def mutate_first(**kw):
        return (replace(windows[0],**kw),*windows[1:])
    reject(batch,mutate_first(left=-1),packets)
    reject(batch,mutate_first(limits=(4*MS,)),packets)
    reject(batch,mutate_first(limits=(4*MS,False)),packets)
    first = windows[0].block
    reject(batch,mutate_first(block=replace(first,component='h')),packets)
    group,source,key,score = x.candidate[0]
    altered = replace(key,image=replace(key.image,ordinal=key.image.ordinal+1))
    changed = ((group,source,altered,score),*x.candidate[1:])
    reject(batch,windows,(replace(x,candidate=changed),y,z))
    # Reusing a source under another segment name cannot make it independent.
    copy = replace(first,schedule=replace(PLAN,segment='again'),
                   keys=tuple(replace(k,segment='again') for k in first.keys))
    def rename_segment(rows):
        return tuple((replace(c,segment='again'),v) for c,v in rows)
    def rename_forecasts(rows):
        return tuple((g,s,replace(k,segment='again'),v) for g,s,k,v in rows)
    again = Packet('x','again',rename_segment(x.first),rename_segment(x.second),
                   rename_forecasts(x.candidate),rename_forecasts(x.comparator))
    assert batch((replace(windows[0],block=copy),),(again,))[0][0][2] == items[0]
    reject(batch,windows+(replace(windows[0],block=copy),),(*packets,again))
    # Real distinct sources may agree. A consistently renamed copy can mimic this.
    agree = replace(y,candidate=y.comparator,comparator=y.candidate)
    def rename_panel(rows):
        return tuple((replace(c,source='y'),review) for c,review in rows)
    def rename_arm(rows):
        return tuple((g,'y',k,v) for g,_,k,v in rows)
    forged = Packet('y',x.segment,rename_panel(x.first),rename_panel(x.second),
                    rename_arm(x.candidate),rename_arm(x.comparator))
    assert agree == forged
    same = batch(windows,(x,agree,z))
    assert same[1]['g'] == (2,{(2,'10','01'):2},{})
    assert batch(windows,(x,forged,z)) == same != original
    print('LIMIT coherent false provenance indistinguishable from two agreeing sources')


if __name__ == '__main__':
    assert __debug__
    main()
