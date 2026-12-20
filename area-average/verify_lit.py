"""Independent reduction of reported contact scores using only the text rows."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIMES = (2,8,12,14,16)
WIDTHS = ('point','reference','matched','prediction')
SETS = {'plane':range(1,9), 'outside':range(9,13)}
TOL = D('1e-12')


def winner(x):
    return 'tie' if abs(x)<=TOL else 'table' if x>0 else 'neural'


def close(a,b):
    assert a.is_finite() and abs(a-b)<=D('1e-14')


def check(text):
    rows = [row.split() for row in text.splitlines()[3:]]
    assert len(rows)==310

    index = {}
    for row in rows:
        length = {'clip':3,'terms':3,'lamp':4,'group':4}[row[0]]
        key = tuple(row[:length])
        assert key not in index
        index[key] = row[length:]

    def get(*key):
        return index[tuple(map(str,key))]

    totals = [0]*4
    for t,name in product(TIMES,('neural','table','omitted','target')):
        counts = list(map(int,get('clip',t,name)))
        assert len(counts)==4 and min(counts)>=0
        assert max(sum(counts[:2]),sum(counts[2:]))<=2*221*12
        totals = [a+b for a,b in zip(totals,counts)]

    gaps,losses,drops = {},{},{}
    for t,w in product(TIMES,WIDTHS):
        for name,ids in SETS.items():
            group = get('group',t,w,name)
            lamps = [get('lamp',t,w,i) for i in ids]
            assert len(group)==7 and all(len(l)==5 for l in lamps)
            for row in [group,*lamps]:
                n,b,o,gap = map(D,row[:4])
                assert min(n,b,o)>=0 and winner(n-b)==winner(gap)==row[4]
                close(n-b,gap)
                if t not in (8,12):
                    assert n==b==o==gap==0
            for j in range(4):
                close(sum(D(l[j]) for l in lamps)/len(ids),D(group[j]))
            key = t,w,name
            gaps[key] = D(group[3])
            losses[key] = tuple(map(D,group[:3]))
            individual = [D(l[3]) for l in lamps]
            reduced = [(sum(individual)-x)/(len(ids)-1) for x in individual]
            for x,y in zip((min(reduced),max(reduced)),map(D,group[5:])):
                close(x,y)
                assert winner(x)==winner(y)
            drops[key] = min(reduced),max(reduced)

    terms = {}
    for t,group in product(TIMES,SETS):
        cross,square,delta = map(D,get('terms',t,group))
        close(cross+square,delta)
        close(gaps[t,'matched',group]-gaps[t,'reference',group],delta)
        terms[t,group] = cross,square,delta
        for a,b in [('reference','matched'),('point','prediction')]:
            assert losses[t,a,group][2]==losses[t,b,group][2]
    return gaps,losses,drops,terms,totals


def summary(text):
    gaps,losses,drops,terms,totals = check(text)
    doc = (HERE/'LitResults.md').read_text().splitlines()
    ratios = []
    for t,g in product((8,12),SETS):
        ref,matched = losses[t,'reference',g],losses[t,'matched',g]
        ratios.extend(ref[j]/matched[j] for j in range(2))
        name = 'Planar' if g=='plane' else 'Off-plane'
        for values in ([gaps[t,w,g] for w in WIDTHS],terms[t,g]):
            row = ' | '.join(f'{v*1000000:+.5f}'.replace('-','−') for v in values)
            assert f'| {t} s | {name} | {row} |' in doc
    assert (round(min(ratios)),round(max(ratios)))==(493,1694)
    print('clipping totals',*totals)
    for t,g in product((8,12),SETS):
        print(t,g,*[f'{gaps[t,w,g]:.6e}' for w in WIDTHS],
              'terms',*[f'{v:.6e}' for v in terms[t,g]])
        for w in WIDTHS:
            print(w, *[f'{v:.5e}' for v in drops[t,w,g]])
    for label in ('lamp','group'):
        rows = [s.split() for s in text.splitlines()[3:]
                if s.split()[0]==label and s.split()[1] in ('8','12')]
        print(label,'omission exceptions',sum(D(r[6])-D(r[j])<=TOL for r in rows for j in (4,5)))
        for w in WIDTHS:
            chosen = [r[8] for r in rows if r[2]==w]
            print(w,*(chosen.count(a) for a in ('neural','table','tie')))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    summary((HERE/'lit.txt').read_text())
