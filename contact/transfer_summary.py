"""Report primary comparisons and counts with and without repeated sets."""
from collections import Counter
from pathlib import Path
from transfer import study,material,METHODS
from enclose import S

HERE = Path(__file__).resolve().parent


def describe(rows):
    counts = Counter(row[-1] for row in rows)
    assert set(counts) <= {'win','loss','tie','unresolved'}
    labels = [counts[k] for k in ('win','loss','tie','unresolved')]
    certified = [sum(int(r[j]) for r in rows) for j in (9,14)]
    width = max(int(r[j+1])-int(r[j]) for r in rows for j in (7,12))
    return len(rows),*labels,*certified,format(width/S,'.9e')


def summary(lines):
    data = [raw.split() for raw in lines]
    archive = dict(study.reports())
    assert len(data) == 3120
    print('Group model event n win loss tie unresolved exact_two exact_one max_width')
    for method in METHODS:
        for event in material.EVENTS:
            rows = [r for r in data if r[:2] == [method,event]]
            unique = {}
            assert len(rows)==260
            for r in rows:
                feasible = archive[tuple(r[2:5])]
                assert unique.setdefault(feasible,r)[5:] == r[5:]
            print('Full',method,event,*describe(rows))
            print('Unique',method,event,*describe(list(unique.values())))
            if event=='Dry':
                main = [r for r in rows if r[2]=='1' and r[4]=='levels']
                assert len(main)==13
                print('Primary',method,event,*describe(main))
    print('Dry Levels e=1 model cm optimum two_lo two_hi two_bias one_lo one_hi one_bias decision')
    for r in data:
        if r[1:3] == ['Dry','1'] and r[4]=='levels':
            def fmt(j):
                return format(int(r[j])/S,'.9e')
            print('Case',r[0],r[3],*(fmt(j) for j in (5,7,8,10,12,13,15)),r[-1])


if __name__ == '__main__':
    summary((HERE/'transfer.txt').read_text().splitlines())
