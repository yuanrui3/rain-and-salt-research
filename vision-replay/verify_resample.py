"""Independent integer-ms derivation for every output row of the ns search."""
import csv
from io import StringIO
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from resample import render


def expected(d,p,rule):
    nearest=rule=='nearest'
    linear=rule in ('linear','held_linear')
    # Each residue occurs 60 times. An exact capture is a single parent.
    residues=range(p,50,10)
    later=60*sum(r>25 for r in residues) if nearest else 60*sum(r!=0 for r in residues) if linear else 0
    cancel=0
    if rule=='available':
        unavailable=0
        frames=60+int((p-d)%50>=10)
        target=1050+d+(p-d)%10
    elif rule=='floor':
        unavailable=60*sum(r<d for r in residues)
        frames=60
        target=1050+p
    else:
        frames=61
        target=1030+p-10*(p>5)
        if nearest:
            unavailable=60*sum(r>25 or r<d for r in residues)
        elif rule=='linear':
            unavailable=300-60*int(p==0 and d==0)
            # Only the transition midpoint can hide a joint inversion.
            cancel=int(p==5 and d>25)
        else:
            assert rule=='held_linear'
            unavailable=0
    first_available_tick=1050+d+(p-d)%10
    decision=(first_available_tick-target)//10
    # The first nonunit fraction occurs at the first tick strictly after 1000.
    changed=(first_available_tick-(1000+(p or 10)))//10 if linear else decision
    evidence=1050+d
    feasible=max(target,evidence)
    issued=feasible if rule=='held_linear' else target
    times=tuple(x*10**6 for x in (target,issued,evidence,feasible))
    bounds=tuple(x-y for x in (times[0],times[3]) for y in (1050000000,1000000001))
    return (d,p,rule,300,unavailable,later,frames,changed,decision,unavailable-cancel,*times,*bounds)


def verify():
    stream=StringIO()
    render(stream)
    table=list(csv.reader(stream.getvalue().splitlines()))
    assert len(table)==201 and len(table[0])==18
    header=table[0]
    assert header[:10]==['delay_ms','phase_ms','rule','rows','unavailable','future_capture',
                         'frames','value_changes','decision_changes','suffix_changes']
    assert header[10:]==[f'clear_{k}_ns' for k in ('target','issue','evidence','feasible')]+[
        f'{clock}_lag_{edge}_ns' for clock in ('target','feasible') for edge in ('min','max')]
    rows=iter(table[1:])
    for d in (0,5,25,55):
        for p in range(10):
            for rule in ('available','floor','nearest','linear','held_linear'):
                actual=next(rows)
                want=list(map(str,expected(d,p,rule)))
                assert actual==want,(actual,want)
                if (d,p) in ((25,5),(55,5),(0,0)):
                    print(','.join(actual))
    data=stream.getvalue().encode()
    path=ROOT/'Resample.csv'
    assert path.read_bytes()==data
    print('PASS 200 summaries, 60000 table estimates, exact delay and phase formulas')


if __name__=='__main__':
    assert __debug__ and not sys.argv[1:]
    verify()
