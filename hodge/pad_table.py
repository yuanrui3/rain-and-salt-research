"""Read the paired padding diagnostic and audit its comparisons."""
from collections import Counter
from itertools import product
from math import isfinite

STATES = ('win','tie','loss')
ORIGINS = tuple(product(range(4),repeat=2))
KEYS = tuple(product((0,5),('plane','outside')))


def parse(lines):
    rows,changes = {},{}
    for line in lines:
        tag,x,y,*data = line.split()
        origin = int(x),int(y)
        assert origin in ORIGINS
        if tag=='change':
            mode,*values = data
            assert mode in ('Chart','Linear') and (origin,mode) not in changes
            blocks,sites,inner = map(int,values)
            assert 0<=blocks<=80 and 0<=inner<=sites<=144
            assert sites-inner<=56 and sites<=16*blocks
            if set(origin)<={0,3}:
                assert (blocks,sites,inner)==(0,0,0)
            changes[origin,mode] = blocks,sites,inner
        else:
            assert tag=='contrast'
            mm,group,*values = data
            k = int(mm),group
            assert k in KEYS and (origin,k) not in rows and len(values)==8
            def read(a,b,d,label):
                a,b,d = map(float,(a,b,d))
                assert isfinite(a) and isfinite(b) and a>=0 and b>=0 and a-b==d
                assert label==('tie' if abs(d)<=1e-12 else 'loss' if a>b else 'win')
                return a,b,d,label
            rows[origin,k] = read(*values[:4]),read(*values[4:])
    assert len(rows)==64 and len(changes)==32
    for (o,k),(before,after) in rows.items():
        for i,m in enumerate(('Linear','Chart')):
            if changes[o,m][1]==0 or (k[0]==0 and changes[o,m][2]==0):
                assert before[i]==after[i]
    return rows,changes


def tables(lines):
    rows,changes = parse(lines)
    def decision(o,i):
        return all(rows[o,k][i][3]=='win' for k in KEYS)
    def counts(pairs):
        return ' | '.join(str(pairs[a,b]) for a,b in product(STATES,repeat=2))
    labels = ' | '.join(a+' → '+b for a,b in product(STATES,repeat=2))
    yield '| mm | Lamps | '+labels+' |'
    yield '|---|---|'+'---:|'*9
    for k in KEYS:
        transitions = Counter((rows[o,k][0][3],rows[o,k][1][3]) for o in ORIGINS)
        yield f'| {k[0]} | {k[1]} | '+counts(transitions)+' |'
    yield ''
    yield '| x | y | Linear | Chart | With copies | Without copies |'
    yield '|---|---|---|---|---|---|'
    for o in ORIGINS:
        cells = [' / '.join(map(str,changes[o,m])) for m in ('Linear','Chart')]
        cells += ['pass' if decision(o,i) else 'fail' for i in (0,1)]
        yield f'| {o[0]} | {o[1]} | '+' | '.join(cells)+' |'


if __name__=='__main__':
    from pathlib import Path
    print(*tables(Path(__file__).with_name('pad.txt').read_text().splitlines()),sep='\n')
