"""Four noisy bits on a known irregular clock. No real observations."""
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(1,str(Path(__file__).resolve().parents[1]/'vision-order'))
from cadence import adapter
from order import WORDS, HALF, pool, risk, distance

RATES=(25,100,50,20)
ACQUIRED=(4,5,6)
ANALYTIC=(1,5,20,100)


def joint(w,gaps,d):
    low=high=HALF
    for y,n in zip(w,(0,)+gaps):
        total=low+high
        bias=(low-high)*F(d-2,d)**n
        low=(total+bias)*(3-2*y)/8
        high=(total-bias)*(1+2*y)/8
    return low,high


def votes(w):
    return w[-1],sum(w[:-1])


def compare(gaps,d):
    mass={w:joint(w,gaps,d) for w in WORDS}
    assert all(sum(v[k] for v in mass.values())==HALF for k in (0,1))
    rules=tuple(pool(mass,k) for k in (lambda w:w[-1],votes,lambda w:w))
    now,count,order=rules
    assert all(now[w]==F(1+2*w[-1],4) for w in WORDS)
    brier=tuple(risk(rule,mass) for rule in rules)
    error=tuple(sum(mass[w][int(rule[w]<HALF)] for w in WORDS) for rule in rules)
    ties=tuple(sum((sum(mass[w]) for w in WORDS if r[w]==HALF),F()) for r in rules)
    assert brier[0]==F(3,16) and error[0]==F(1,4) and ties[0]==0
    for i,j in ((0,1),(1,2),(0,2)):
        assert brier[i]-brier[j]==distance(rules[i],rules[j],mass)
        assert error[i]>=error[j]
    changed=tuple(w for w in WORDS if (count[w]>=HALF)!=(order[w]>=HALF))
    assert all(0<votes(w)[1]<3 for w in changed)
    disagree=sum((sum(mass[w]) for w in changed),F())
    assert error[1]-error[2]==sum(abs(mass[w][1]-mass[w][0]) for w in changed)
    if len(set(gaps))==1:
        assert not changed
    return mass,rules,changed,disagree,(brier[0]-brier[1],brier[1]-brier[2],*error,*ties)


def grid():
    for d in RATES:
        for g in product(ACQUIRED,repeat=3):
            yield 'fixture',d,adapter(g)
    for g in product(ANALYTIC,repeat=3):
        yield 'analytic',25,g


def render(out):
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(('source','switch','first_ms','middle_ms','last_ms','changed_words',
                     'disagreement_mass_exact','brier_now_minus_count','brier_count_minus_order',
                     'error_now','error_count','error_order','tie_now','tie_count','tie_order'))
    for source,d,gaps in grid():
        _,_,words,prob,values=compare(gaps,d)
        bits=' '.join(''.join(map(str,w)) for w in words)
        writer.writerow((source,F(1,d),*(10*g for g in gaps),bits,prob,
                         *(format(float(v),'.12g') for v in values)))


if __name__=='__main__':
    assert __debug__
    render(sys.stdout)
