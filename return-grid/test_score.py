"""Synthetic checks only. No field files opened."""
from fractions import Fraction as F
from contextlib import redirect_stdout
from io import StringIO
from itertools import product

from predict import ANCHORS, QUERIES, format_table, predict
from score import assess, report
from check_grid import verify


def synthetic():
    saved = {0:(2,2), 4:(0,0)}
    query = {1:(0,0), 3:(F(1,2),)*2}
    for convex in (False,True):
        fitted = predict(saved,query.keys(),convex)
        p,j,e,_,_ = assess(saved,query,convex,fitted)
        assert p == 0 and j == (F(3,8) if convex else F(1,4)) and e >= j
    for convex in (False,True):
        for a,b,c,d in product(range(3),repeat=4):
            saved = {0:(a,a), 2:(1,1), 9:(d,d)}
            obs = {1:(b,b), 5:(c,c)}
            def shifted(series):
                return {t:(x-21,y-21) for t,(x,y) in series.items()}
            z = predict(saved,obs.keys(),convex)
            v = predict(shifted(saved),obs.keys(),convex)
            assert z[:3] == v[:3] and shifted(z[3]) == v[3]
            assert all(v[4][i] == x-21 for i,x in z[4].items())
            assert assess(saved,obs,convex,z) == assess(shifted(saved),shifted(obs),convex,v)


def locking():
    row = dict.fromkeys(ANCHORS+QUERIES,'1.000')
    row.pop(35)
    records = [('HSM',row)]
    table = format_table(records)
    assert len(table.splitlines()) == 17
    prior = {('HSM',p,s,g):F(0) for p,s,g in
             product(('printed','rounded'),('monotone','convex'),('all','ten'))}
    with redirect_stdout(StringIO()) as capture:
        report(records,table,prior)
    for line in capture.getvalue().splitlines()[1:]:
        assert line.split()[3:9] == ['0']*5+['-']
    row[1],row[15] = '8.12','2.789'
    assert format_table(records) == table
    row[0] = '2.000'
    try:
        report(records,table,prior)
    except ValueError:
        return
    raise AssertionError('anchor change not detected')


def certificates():
    times = sorted(ANCHORS+QUERIES)
    lines = ['plot,'+','.join(map(str,times))]
    records = []
    for i,name in enumerate(('HSM','LKT','UAT')):
        samples = {t:f'1.{(13*t+17*i)%91:03d}' for t in times}
        samples[5] = '1.02'
        if not i:
            samples.pop(35)
        records.append((name,samples))
        lines.append(name+','+','.join(samples.get(t,'-') for t in times))
    locked = format_table(records)
    pred = locked.splitlines()
    verify(lines,pred)
    prior = {}
    from predict import cases
    for key,_,(d,*_) in cases(records):
        prior[(*key,'ten')] = d
        prior[(*key,'all')] = d  # Only the coarse lower bound in this fixture.
    with redirect_stdout(StringIO()) as capture:
        report(records,locked,prior)
    scores = capture.getvalue().splitlines()
    verify(lines,pred,scores)
    for tab,i,j in [(0,1,3),(0,3,7),(0,5,8),(1,1,4),(1,7,8)]:
        copy = [pred[:],scores[:]]
        fields = copy[tab][i].split()
        fields[j] = '98765'
        copy[tab][i] = ' '.join(fields)
        try:
            verify(lines,*copy)
        except (AssertionError,StopIteration):
            continue
        raise AssertionError('corruption accepted')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    synthetic()
    locking()
    certificates()
    print('162 translation checks, conflict, missing query and lock controls passed')
