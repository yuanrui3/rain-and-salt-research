"""Audit the supplied materials independently of score eligibility."""
from collections import Counter
from copy import deepcopy
from itertools import product
from math import inf, nan
import test_pair as fixture

m = fixture.m
FAULTS = tuple(product(('rough','light','normal'),(nan,inf,-inf)))


def corrupt(source, fault):
    value = deepcopy(source)
    key, x = fault
    if key == 'normal':
        value[key][0] = x
    else:
        value[key] = x
    return value


def invalid(records):
    bad = []
    for name, side, value in records:
        if value is not None:
            try:
                m.appearance(value)
            except ValueError:
                bad.append((name, side))
    return bad


def freeze(arms):
    return m.reference(*arms,2,fixture.CAL)


def references():
    arms = fixture.branch(False), fixture.branch(True)
    for k in sorted(arms[0]['signals']):
        if k == 'absent':
            continue
        for side, missing in product(range(2),(False,True)):
            ctrl = deepcopy(arms)
            if missing:
                ctrl[1-side]['signals'][k] = None
            base = freeze(ctrl)
            for fault in FAULTS:
                trial = deepcopy(ctrl)
                signals = trial[side]['signals']
                signals[k] = corrupt(signals[k],fault)
                bad = invalid((key,i,v) for i,a in enumerate(trial)
                              for key,v in a['signals'].items())
                try:
                    result = freeze(trial)
                except ValueError:
                    result = None
                yield k,side,missing,bad,base,result


def candidates():
    arms = fixture.branch(False), fixture.branch(True)
    targets = freeze(arms)
    exact = fixture.candidate(arms)
    for target in targets[0]:
        k = target.key
        for side, fault in product(range(2), (*FAULTS,None)):
            trial = deepcopy(exact)
            template = trial[k][side]['material'] or trial['shared'][side]['material']
            trial[k][side]['material'] = corrupt(template,fault) if fault else None
            bad = invalid((key,i,row['material']) for key,v in trial.items()
                          for i,row in enumerate(v))
            yield target,side,fault is None,bad,m.score(targets,trial)


def report():
    counts = Counter()
    for k,side,missing,bad,base,result in references():
        assert bad == [(k,side)]
        assert result is None or result == base
        counts['reference','other missing' if missing else 'both present',
               'rejected' if result is None else 'accepted',sum(t.joint for t in base[0])] += 1
    for t,side,missing,bad,row in candidates():
        assert bad == ([] if missing else [(t.key,side)])
        assert row['eligible']==1 and row['state_mae']==0
        assert row['mae'] in (None,(0.,)*4)
        group = 'joint' if t.joint else 'hidden' if t.route=='unobservable' else 'other visible'
        counts['candidate',group,'missing' if missing else 'invalid',row['complete']] += 1
    for key,n in sorted(counts.items()):
        print(*key,n)


if __name__=='__main__':
    report()
