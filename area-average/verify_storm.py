"""Reconstruct light group summaries and differences from individual lamp rows."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {'plane':range(1,9),'outside':range(9,13)}
ARMS = ('main','both','scaled','coarse')
VIEWS = ('resolved','pooled')
SETTINGS = tuple(product(('packed','continuous'),('all','without30')))


def sign(x):
    return 'tie' if abs(x)<=D('1e-9') else 'up' if x>0 else 'down'


def parse(text):
    entries = {}
    lengths = {'score':6,'clip':3,'terms':4,'change':6}
    for line in text.splitlines():
        a = line.split()
        if a[1]=='precision':
            continue
        n = lengths[a[0]]
        k = tuple(a[:n])
        assert k not in entries
        entries[k] = a[n:]
    assert len(entries)==9+4*(4*2*14+3*2*2+2)
    for method,precision in [('target','packed'),*product(ARMS,('packed','continuous'))]:
        counts = list(map(int,entries['clip',method,precision]))
        assert len(counts)==4 and min(counts)>=0
        assert max(sum(counts[:2]),sum(counts[2:]))<=164*16*12*(2 if method=='target' else 4)
    result = {}
    for (precision,sample),arm,view in product(SETTINGS,ARMS,VIEWS):
        k = precision,sample,arm,view
        for label in (*map(str,range(1,13)),*GROUPS):
            d,e,m = map(D,entries[('score',*k,label)])
            assert min(d,e,m)>=0 and abs(e*e-m*m-d*d/4)<D('1e-14')
            result[(*k,label)] = (d,e,m)
        for label,lamps in GROUPS.items():
            for j,reported in enumerate(result[(*k,label)]):
                average = sum(result[(*k,str(i))][j]**2 for i in lamps)/len(lamps)
                assert abs(average.sqrt()-reported)<D('1e-12')
    for k,g in product(SETTINGS,GROUPS):
        def get(arm,view):
            return result[(*k,arm,view,g)]
        for other,view in product(('main','scaled','coarse'),VIEWS):
            delta = [sign(x-y) for x,y in zip(get('both',view),get(other,view))]
            assert entries[('change',*k,other,view,g)]==delta
        def diff(view,j):
            return get('both',view)[j]**2-get('main',view)[j]**2
        a,b,c,v = map(D,entries[('terms',*k,g)])
        for err in (a-diff('resolved',2),b-diff('resolved',0)/4,
                    c-diff('pooled',0),c+v-4*b,a+b-diff('resolved',1)):
            assert abs(err)<D('1e-14')
    return result


def summary(text):
    result = parse(text)
    doc = (HERE/'StormResults.md').read_text()
    for method,name in zip(ARMS,('Lower weight','Higher weight','Scaled control','Uncorrected solver')):
        cols = [f"{result['packed','all',method,'resolved',g][i]*1000000:.2f}"
                for i in (0,1) for g in GROUPS]
        assert '| '+' | '.join([name,*cols])+' |' in doc
    shares = []
    for g in GROUPS:
        def change(view,i):
            return (result['packed','all','both',view,g][i]**2
                    -result['packed','all','main',view,g][i]**2)
        d = change('resolved',0)
        shares.extend((100*change('pooled',0)/d,25*d/change('resolved',1)))
    for v in shares:
        assert f'{v:.2f}%' in doc
    for k,view,g in product(SETTINGS,VIEWS,GROUPS):
        def get(arm,probe):
            return result[(*k,arm,view,probe)]
        def gap(probe,i):
            return get('both',probe)[i]-get('main',probe)[i]
        directions = [sign(gap(str(i),0)) for i in GROUPS[g]]
        print(*k,view,g,*(f'{gap(g,i):+.5e}' for i in range(2)),
              *(directions.count(w) for w in ('up','tie','down')))
    print('PASS all lamp summaries, contrasts, identities and control decisions')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    summary((HERE/'storm.txt').read_text())
