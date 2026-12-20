"""Check which observations share source histories. No new model evaluation."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'transition'))
from rollout import generate


def lines(name):
    return [x.split() for x in (ROOT/name).read_text().splitlines()]


def ponds():
    start,events = generate('train')
    assert events.shape==(1024,5,11) and start.shape==(1024,2)
    groups,minutes = Counter(),Counter()
    folds = []
    for i in range(512):
        a,b = events[2*i:2*i+2]
        assert np.array_equal(a,b[[0,2,1,3,4]])
        assert np.array_equal(start[2*i],start[2*i+1])
        assert a[1,8]>0 and a[2,8]==0
        # Generator alternates the temperature sign of the wet event.
        assert (a[1,3]<0)==(i%2==0)
        duration = int(a[3,2]/60)
        assert duration*60==a[3,2] and duration in range(8,145,8)
        minutes[duration]+=1
        if 24<=duration<=56:
            key = duration,i%2
            folds.append(groups[key]%4)
            groups[key]+=1
    assert len(folds)==164 and len(groups)==10
    recorded = lines('observations/results.txt')
    assert [f'{m}={minutes[m]}' for m in range(24,57,8)]==recorded[1][3:]
    assert [minutes[m] for m in (24,32,40,48,56)] == [38,33,43,25,25]
    assert (minutes[64],minutes[128]) == (32,24)
    for method in ('limit','coarse','learned'):
        assert [(row[0],row[1]) for row in recorded
                if len(row)>2 and row[2]==method and row[0] in ('64','128','pooled')
                ] == [('64','32'),('128','24'),('pooled','56')]
    rows = lines('deletion/scores.txt')[1:]
    by_pair = defaultdict(set)
    for i,fold,channel,*_ in rows:
        assert int(fold)==folds[int(i)]
        by_pair[int(i)].add(channel)
    assert len(rows)==820 and set(by_pair)==set(range(164))
    assert all(group=={'ice','continuous_rough','continuous_normal','byte_rough',
                       'byte_normal'} for group in by_pair.values())
    fold_counts = [folds.count(j) for j in range(4)]
    assert fold_counts==list(map(int,lines('penalties/weather.txt')[0][3:7]))
    assert fold_counts == [45,42,39,38]
    return len(folds),fold_counts


def repeats(rows, archive, width, count):
    # Group by event, material (if fitted), and exact feasible set.
    # Compare every archived output column, including the numerical bounds.
    groups = {}
    for row in rows:
        key = (*row[:width],archive[tuple(row[width:width+3])])
        result = tuple(row[width+3:])
        assert groups.setdefault(key,result) == result
    assert len(groups)==count


def contact():
    # Sets refer to the same path on one fixed surface.
    archive = {}
    for tag,e,x,m,intervals,*_ in lines('contact/admissible.txt'):
        key = (e,x,m)
        assert tag=='case' and key not in archive
        archive[key] = tuple(tuple(map(Q,s.split(':'))) for s in intervals.split(','))
        runs = archive[key]
        assert all(0 <= lo <= hi <= 1 for lo,hi in runs)
        assert all(a[1]<b[0] for a,b in zip(runs,runs[1:]))
    assert len(archive)==260 and len(set(archive.values()))==36
    primary = Counter(p for (e,x,m),p in archive.items() if e=='1' and m=='levels')
    assert sorted(primary.values())==[1,3,4,5]
    ordered = [archive['1',str(i),'levels'] for i in range(-6,7)]
    sets = list(dict.fromkeys(ordered))
    assert [primary[p] for p in sets] == [5,3,1,4]
    assert [s for s in sets for _ in range(primary[s])] == ordered
    events = {'Hold','Dry','Wash','Clear','Left','Right'}
    a = lines('contact/continuation.txt')
    b = lines('contact/transfer.txt')
    assert len(a)==1560 and len(b)==3120
    keys = {(event,*key) for event in events for key in archive}
    assert {tuple(row[:4]) for row in a}==keys
    assert {tuple(row[:5]) for row in b}=={
        (model,*key) for model in ('neural','table') for key in keys}
    repeats(a,archive,1,216)
    repeats(b,archive,2,432)
    for rows,width,count in ((a,1,216),(b,2,432)):
        altered = [r.copy() for r in rows]
        row = next(r for r in altered if r[width-1:width+3]==['Dry','1','-6','levels'])
        row[-1] = 'changed'
        try:
            repeats(altered,archive,width,count)
        except AssertionError:
            pass
        else:
            raise AssertionError('A changed repeated score was accepted')
    winning = [archive[e,x,m] for method,event,e,x,m,*r in b if
               (method,event,e,m,r[-1])==('table','Dry','1','levels','win')]
    assert len(winning)==4 and len(set(winning))==2
    return len(archive), len(set(archive.values())), [primary[p] for p in sets]


if __name__=='__main__':
    print('Storm pairs and fold sizes',*ponds())
    print('Reports, distinct sets and primary multiplicities',*contact())
