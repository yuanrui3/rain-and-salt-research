"""Timing-only O1c adapter and independent four-observation oracle on invented streams."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(1,str(Path(__file__).resolve().parents[1]/'vision-order'))
from test_windows import fixture,run,A,MS,S
from order import WORDS, HALF, sensor, risk, distance

BASE = (5,5,5)
UNIT = 10*MS


def extract(gaps,mutate):
    # Nominal fixture image 60 is at A+1s. End each test window there.
    def warp(i,kind,row):
        j = max(0,min(i-57,3))
        dt = (5*(3-j)-sum(gaps[j:]))*UNIT
        fields = {'eof':row.eof+dt,'logged':row.logged+dt}
        if kind!='model':
            fields['sof'] = row.sof+dt
        elif mutate and i>60:
            fields['lanes']=(1,0,0,1)
        return replace(row,**fields)
    slots,_,_ = run(fixture(last=65,transform=warp),origin=A+S)
    assert len(slots)==1 and slots[0].status=='ready' and slots[0].anchor.capture==A+S
    return slots[0].features


def adapter(gaps):
    features=extract(gaps,False)
    assert features==extract(gaps,True)
    stamp = [row[0] for row in features[-4:]]
    assert stamp[-1]==0 and all(t%UNIT==0 for t in stamp)
    observed=tuple((b-a)//UNIT for a,b in zip(stamp,stamp[1:]))
    assert observed==gaps
    return observed


def posterior(word,gaps):
    p=HALF
    for y,steps in zip(word,(0,)+gaps):
        p = HALF+(p-HALF)*F(23,25)**steps
        p = 3*p/(1+2*p) if y else p/(3-2*p)
    return p


def joint(word,gaps):
    low,high=HALF,HALF
    for y,steps in zip(word,(0,)+gaps):
        for _ in range(steps):
            low,high = (24*low+high)/25,(low+24*high)/25
        low,high = (low/4,high*3/4) if y else (low*3/4,high/4)
    return low,high


def metrics(rule,mass):
    missed=2*sum(mass[w][1] for w in WORDS if rule[w]<HALF)
    post=sum(sensor((1,1,1,0),w) for w in WORDS if rule[w]>=HALF)
    return missed,post


def check():
    index={w:posterior(w,BASE) for w in WORDS}
    print('| Gaps in ms | Excess Brier × 1000 | Vote disagreement | Miss by time | Miss by index | First clear by time | First clear by index | P(1 given 0001) by time |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for controls in product((4,5,6),repeat=3):
        gaps=adapter(controls)
        timed={w:posterior(w,gaps) for w in WORDS}
        mass={w:joint(w,gaps) for w in WORDS}
        assert sum(map(sum,mass.values()))==1
        assert all(timed[w]==mass[w][1]/sum(mass[w]) for w in WORDS)
        gain=risk(index,mass)-risk(timed,mass)
        assert gain==distance(index,timed,mass)
        if gaps==BASE:
            assert timed==index and gain==0
        disagree=sum((sum(mass[w]) for w in WORDS if (timed[w]>=HALF)!=(index[w]>=HALF)),F())
        t,u=metrics(timed,mass)
        i,j=metrics(index,mass)
        values=(1000*gain,disagree,t,i,u,j,timed[(0,0,0,1)])
        print('|',' '.join(str(10*x) for x in gaps),'|',' | '.join(f'{float(v):.8f}' for v in values),'|')


if __name__=='__main__':
    assert __debug__
    check()
