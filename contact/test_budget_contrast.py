"""Explicit tables and every ordered starting pair, independent of map parameters."""
from itertools import product
from pathlib import Path
from budget_contrast import classes,saturation,terminal,unrestricted


def levels(n,stop):
    tables={tuple(range(n+1))}
    for _ in range(stop+1):
        yield tables
        tables=tables|{tuple(min(n,max(0,x+d)) for x in table)
                       for table in tables for d in (-1,1)}


def test(n):
    past=list(levels(n,2*n+2))
    future=list(levels(n,n+1))
    maps=sorted(past[-1])
    ids={f:j for j,f in enumerate(maps)}
    outputs={tuple(a-b for a,b in product(f,repeat=2)):i for i,f in enumerate(maps)}
    label={f:outputs[tuple(a-b for a,b in product(f,repeat=2))] for f in maps}
    # Equal labels mean equality on every ordered starting pair.
    classes_by_h=[]
    for suffixes in future:
        keys=sorted(suffixes)
        classes_by_h.append([tuple(label[tuple(g[x] for x in f)] for g in keys) for f in maps])
    for b,valid in enumerate(past):
        observed=[len({keys[ids[f]] for f in valid}) for keys in classes_by_h]
        goal=len({f for f in valid if len(set(f))>1})+int(any(len(set(f))==1 for f in valid))
        assert observed==[classes(n,b,h) for h in range(n+2)],(n,b,observed)
        assert observed[0]==terminal(n,b)
        assert observed[-1]==goal==unrestricted(n,b)
        assert observed.index(goal)==saturation(n,b),(n,b,observed)
    return len(future)*len(past)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print('PASS',sum(test(n) for n in range(9)),'cap, past and future combinations')

    doc=Path(__file__).with_name('BudgetContrast.md').read_text()
    for b in (0,1,8,9,10,16,17,33,50,255,510,4000):
        h=saturation(255,b)
        now=classes(255,b,0)
        one=classes(255,b,1)
        full=classes(255,b,h)
        before=f'{classes(255,b,h-1):,}' if h else '—'
        assert now==terminal(255,b) and full==unrestricted(255,b)
        assert not h or classes(255,b,h-1)<full
        assert f'| {b:,} | {now:,} | {one:,} | {h} | {before} | {full:,} |' in doc
