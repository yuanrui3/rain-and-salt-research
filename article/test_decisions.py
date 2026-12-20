"""Reconcile three distinct questions with the archived responses."""
from decimal import Decimal as D
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def evidence():
    weather = [s.split() for s in (ROOT/'penalties/weather.txt').read_text().splitlines()]
    mae = {r[1]:D(r[6]) for r in weather if r[0]=='errors' and r[2]=='average'}
    drift = {r[1]:D(r[-1]) for r in weather if r[0]=='modes' and r[2]=='ice'}
    assert drift['both'] < drift['main'] and mae['coarse'] < mae['main'] < mae['both']
    reduction = 100*(1-drift['both']/drift['main'])
    cost = 100*(mae['both']/mae['main']-1)
    ratio = mae['both']/mae['coarse']

    def data(name):
        for line in (ROOT/'contact'/name).read_text().splitlines():
            yield line.split()

    sets = {int(x):p for _,e,x,m,p,*_ in data('admissible.txt') if (e,m)==('1','levels')}
    assert sorted(sets)==list(range(-6,7)) and len(set(sets.values()))==4
    saved = {}
    for event,e,x,m,*r in data('continuation.txt'):
        if (event,e,m)==('Dry','1','levels'):
            assert r[0:2]==['yes','yes'] and r[4]=='derivative'
            saved[int(x)]=tuple(map(int,r[6:10]))
    assert saved.keys()==sets.keys()
    S = 2**64
    assert all((l-hi)*10**9>S for lo,hi,l,h in saved.values())

    shifts = {'neural':{},'table':{}}
    for method,event,e,x,m,*r in data('transfer.txt'):
        if (event,e,m)!=('Dry','1','levels'):
            continue
        assert r[4]==r[9]=='1'
        a,b,c,d = [int(r[i]) for i in (2,3,7,8)]
        shifts[method][int(x)]=(Q(a-d,S),Q(b-c,S))
    assert all(d.keys()==sets.keys() for d in shifts.values())
    tol = Q(1,10**9)
    assert all(l>tol for l,h in shifts['neural'].values())
    assert sum(h < -tol for l,h in shifts['table'].values())==4
    assert sum(l > tol for l,h in shifts['table'].values())==9
    low,high = map(max,zip(*shifts['neural'].values(),strict=True))
    assert high < Q(1,10**6)
    assert {format(float(v),'.2e') for v in (low,high)} == {'9.01e-07'}
    return reduction,cost,ratio


def check(facts,main,page,extra):
    dr,c,r = facts
    abstract = main.split('## Abstract')[1].split('## 1.')[0]
    limits = main.split('## 4. Interpretation and limits')[1].split('## Reproducibility')[0]
    decisions = extra.split('### 4.11 ')[1].split('\n### ')[0]
    assert f'reduced thickness drift by {dr:.1f}%' in limits
    assert f'increasing mean absolute error in the thickness contrast by {c:.3f}%' in limits
    assert f'{r:.2f} times the uncorrected solver' in limits
    assert 'reduced worst-case normal error with the exact material but increased it with the network' in abstract
    assert 'all 13 primary probe positions' in abstract and 'four distinct sets' in abstract
    assert 'largest increase in root mean square error was 9.01 × 10⁻⁷' in abstract
    assert '9.01 × 10⁻⁷ RMS' in page and '9.01 × 10⁻⁷ RMS' in main
    for text in (page,decisions):
        assert 'reduced worst-case normal error with the exact material and increased it with the network' in text
        assert 'all 13 primary positions' in text or 'all 13 primary probe positions' in text
        assert 'four distinct sets of histories' in text.lower()
    assert 'table improved at four positions and lost at nine' in decisions


if __name__=='__main__':
    facts = evidence()
    docs = [(ROOT/f).read_text() for f in ('PAPER.md','README.md','SUPPLEMENT.md')]
    check(facts,*docs)
    for idx,key in [(0,'0.079%'),(0,'5.09 times'),(0,'but increased it with the network'),
                    (1,'9.01 × 10⁻⁷ RMS'),(2,'lost at nine'),(2,'Four distinct sets of histories')]:
        altered = docs.copy()
        altered[idx] = altered[idx].replace(key,'?')
        try:
            check(facts,*altered)
        except AssertionError:
            continue
        raise AssertionError(key)
    print('PASS schedule drift, response accuracy, memory reversal and six rejected edits')
