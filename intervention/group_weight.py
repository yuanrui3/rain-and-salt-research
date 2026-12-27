"""Compare group and anchor weights while preserving frozen score denominators."""
from collections import Counter
from fractions import Fraction as F
import test_pair as fixture

GROUPS = (20, 21)


def setup():
    arms, frozen = {}, {}
    for g in GROUPS:
        control, action = fixture.branch(False), fixture.branch(True)
        if g == 21:
            action['signals']['physical']['light'] = .125
        for branch in (control,action):
            branch['history']['group'].update(family=f'f-{g}',path=f'p-{g}')
            fixture.seal(branch)
        arms[g] = control, action
        frozen[g] = fixture.m.reference(control,action,2,fixture.CAL)
    return arms, frozen


def encode(arms, name):
    if name not in ('X','Y'):
        raise ValueError('candidate')
    rows = []
    for g in GROUPS:
        for anchor, endpoints in fixture.candidate(arms[g]).items():
            for side, value in enumerate(endpoints):
                if side and name == 'X' and g == 20 and anchor == 'shared':
                    value['raw'] += 3/16
                if side and name == 'Y' and g == 21 and anchor in ('shared','physical'):
                    value['raw'] += 2/16
                rows.append((g, anchor, side, 'mm', value))
    return rows


def evaluate(frozen, rows):
    if set(frozen) != set(GROUPS):
        raise ValueError('group inventory')
    points = {g:{t.key:[None,None] for t in frozen[g][0]} for g in GROUPS}
    seen = set()
    for g, k, i, unit, endpoint in rows:
        if (type(g) is not int or g not in points or k not in points[g] or
                type(i) is not int or i not in (0,1) or unit != 'mm' or (g,k,i) in seen):
            raise ValueError('invalid endpoint index or unit')
        seen.add((g,k,i))
        points[g][k][i] = endpoint
    return {g:fixture.m.score(frozen[g],points[g]) for g in GROUPS}


def summarize(frozen, scores, joint):
    values = []
    for g in GROUPS:
        result = scores[g]
        n = result['eligible'] if joint else len(frozen[g][0])
        mean = result['mae'] if joint else result['state_mae']
        if mean is None or not n:
            return None
        values.append((n,F(mean[0] if joint else mean)))
    equal = sum(v for _,v in values)/len(values)
    pooled = sum(n*v for n,v in values)/sum(n for n,_ in values)
    return (*values,equal,pooled)


def report():
    arms, frozen = setup()
    for name in ('X','Y'):
        rows = encode(arms,name)
        scores = evaluate(frozen,rows)
        assert scores == evaluate(frozen,reversed(rows))
        for joint in (True,False):
            a,b,eq,pool = summarize(frozen,scores,joint)
            print(name,'joint' if joint else 'state',*a,*b,eq,pool)
        counts = Counter()
        for j,(g,k,i,_,_) in enumerate(rows):
            remaining = rows[:j]+rows[j+1:]
            trial = evaluate(frozen,remaining)
            other = 41-g
            assert trial[other] == scores[other]
            assert trial[g]['state_missing'] == (k,)
            assert summarize(frozen,trial,False) is None
            target = next(t for t in frozen[g][0] if t.key == k)
            visible = target.route != 'unobservable'
            assert trial[g]['missing'] == ((k,) if visible else ())
            assert (summarize(frozen,trial,True) is None) == visible
            counts['joint' if target.joint else 'visible' if visible else 'hidden'] += 1
        print(name,'omissions',counts['joint'],counts['visible'],counts['hidden'])


if __name__ == '__main__':
    report()
