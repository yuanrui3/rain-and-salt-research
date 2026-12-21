"""Check archived certificates and tally the predeclared width guarantees."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from width import value,sign,certificate
from refine_table import MATERIALS,GROUPS,ORIGINS,parse as baseline

HERE = Path(__file__).resolve().parent


def parse(lines,prior):
    records = {}
    for line in lines:
        m,x,y,g,old0,new0,old5,new5,window,allwidths,pattern,brackets,coeff = line.split()
        o = int(x),int(y)
        key = m,o,g
        assert key not in records
        j = GROUPS.index(g)
        control = prior[m,o,'Original']
        assert (old0,old5)==(control[j],control[j+2])
        p = tuple(map(F,coeff.split(',')))
        labels = {-1:'win',0:'tie',1:'loss'}
        assert new0==labels[sign(value(p,F(0)))]
        assert new5==labels[sign(value(p,F(1,2)))]
        ok,full,roots,signs = certificate(p)
        assert pattern==''.join({-1:'-',0:'0',1:'+'}[s] for s in signs)
        assert brackets==(','.join(f'{a}:{b}:{n}' for a,b,n in roots) or '-')
        assert all(0<=b-a<=F(1,2**24) for a,b,n in roots)
        assert (int(window),int(allwidths))==(int(ok),int(full))
        assert not full or ok and new0=='win'
        assert not ok or new5=='win'
        assert not (new0!=new5 and 'tie' not in (new0,new5)) or any(n%2 for a,b,n in roots)
        records[key] = old0,new0,old5,new5,ok,full,roots,pattern
    assert set(records)==set(product(MATERIALS,ORIGINS,GROUPS))
    return records


def verdict(data):
    return all(data['analytic',(0,0),g][4] for g in GROUPS)


def count(data):
    for m,g in product(MATERIALS,GROUPS):
        rows = [data[m,o,g] for o in ORIGINS]
        yield (m,g,sum(v[2]=='win' for v in rows),sum(v[2]=='win' and v[4] for v in rows),
               sum(v[4] for v in rows),sum(v[5] for v in rows),
               sum(v[0]!=v[1] for v in rows),sum(v[2]!=v[3] for v in rows),
               sum(bool(v[6]) for v in rows),sum(v[7]=='0' for v in rows))


if __name__=='__main__':
    prior = baseline((HERE/'refine.txt').read_text().splitlines())[1]
    rows = parse((HERE/'width.txt').read_text().splitlines(),prior)
    print(verdict(rows))
    for line in count(rows):
        print(*line)
    for group in GROUPS:
        print(group,rows['analytic',(0,0),group])
