"""Independent checks of all synthetic camera gaps and endpoint denominators."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dropout import METHODS, predict, report
from dropout_oracle import oracle


ANCHORS = set(range(3,9))
DELETIONS = set(range(3,17))
P = (F(1,4), F(0), F(1,8), F(1,2))
RULES = {'common':('current','persistence','history'), 'fallback':('current','fallback')}


def unseen():
    # The sparse mapping raises on any lookup outside the observed prefix.
    for now in range(6,17,2):
        window = range(now-3,now+1)
        for gap in (None,*sorted(DELETIONS)):
            for bits in product((0,1),repeat=4):
                sparse = {k:v for k,v in zip(window,bits) if k!=gap}
                for p in P:
                    out = predict(sparse,now,gap,p)
                    for fill in (0,1):
                        extended = dict.fromkeys(range(3,21),fill)
                        extended.update(sparse)
                        assert predict(extended,now,gap,p) == out
                    if gap not in window:
                        assert out == predict(sparse,now,None,p)
                    if gap == now:
                        assert out == (None,)*4
                    else:
                        assert out[3] == (out[2] if out[2] is not None else out[0])
                        if p==F(1,2):
                            assert out[0] == F(1,2)
                            assert out[1] == (None if gap==now-1 else F(1,2))


def check_row(row,case,p):
    gap = row['gap_tick']
    expect = {m:{t:oracle(case,p,gap,t,m) for t in ANCHORS} for m in METHODS}
    assert row['points'] == expect and row['scheduled'] == 6
    ready = {m:{t for t,x in pts.items() if x is not None} for m,pts in expect.items()}
    assert row['native'] == {m:tuple(sorted(ts)) for m,ts in ready.items()}
    assert row['eligible'] == {m:len(ts) for m,ts in ready.items()}
    used = ready['current'] - ready['history']
    assert row['substitutions'] == tuple(sorted(used))
    assert row['n_substitutions'] == row['added'] == len(used)
    for name,methods in RULES.items():
        panel = row['panels'][name]
        common = set.intersection(*(ready[m] for m in methods))
        gates = {'miss':{3,4,5},'recovery':{6,7}} if case=='event' else {'false_alarm':ANCHORS}
        gates['brier'] = ANCHORS
        assert set(panel['anchors']) == set(gates)
        for endpoint,required in gates.items():
            kept = required & common
            assert panel['anchors'][endpoint] == tuple(sorted(kept))
            assert panel['counts'][endpoint] == len(kept)
            scores = {}
            for m in methods:
                want = None
                if kept and (kept == required or endpoint=='brier'):
                    index = 0 if endpoint=='brier' else 1
                    value = sum(expect[m][t][index] for t in kept)/len(kept)
                    want = 1-value if endpoint=='miss' else value
                assert panel['scores'][m][endpoint] == want
                scores[m] = want
            for i,m in enumerate(methods):
                for prior in methods[:i]:
                    diff = None if scores[m] is None else scores[m]-scores[prior]
                    assert panel['differences'][f'{m}-{prior}/{endpoint}'] == diff
    a,b = (row['panels'][key] for key in ('common','fallback'))
    assert (a['differences']['history-current/brier'] * a['counts']['brier']
            == b['differences']['fallback-current/brier'] * b['counts']['brier'])


def check_ranges(data):
    complete,*deleted = data['rows']
    assert complete['gap_tick'] is None
    assert [x['gap_tick'] for x in deleted] == sorted(DELETIONS)
    for panel,results in data['contrasts'].items():
        # Hand unions of required half-second ticks, independent of both estimators.
        dropped = ({'miss':set(range(3,11)), 'recovery':set(range(9,15)),
                    'false_alarm':DELETIONS} if panel=='common' else
                   {'miss':{6,8,10}, 'recovery':{12,14}, 'false_alarm':{6,8,10,12,14,16}})
        dropped['brier'] = set()
        base = complete['panels'][panel]['differences']
        assert results.keys() == base.keys()
        for key,info in results.items():
            vals = [(row['panels'][panel]['differences'][key],row['gap_tick']) for row in deleted]
            valid = sorted((v,t) for v,t in vals if v is not None)
            assert info['reference']==base[key] and info['defined']==len(valid)
            assert info['unresolved']==tuple(t for v,t in vals if v is None)
            assert set(info['unresolved'])==dropped[key.split('/')[1]]
            assert info['ties']==tuple(t for v,t in vals if v==0)
            assert info['unchanged']==tuple(t for v,t in vals if v==base[key])
            assert info['reversed']==tuple(t for v,t in vals if v is not None and
                                           ((v<0<base[key]) or (base[key]<0<v)))
            for label,index in (('minimum',0),('maximum',-1)):
                extreme = valid[index][0] if valid else None
                assert info[label]['value'] == extreme
                assert info[label]['ticks'] == tuple(t for v,t in valid if v==extreme)


def main():
    if not __debug__:
        raise RuntimeError('assertions required')
    assert METHODS == ('current','persistence','history','fallback')
    unseen()
    table = {}
    for line in Path(__file__).with_name('MemoryTable.md').read_text().splitlines():
        if '| recent |' in line:
            case,prob,_,loss,miss,false = map(str.strip,line.strip('|').split('|'))
            table[case,F(prob)] = (F(loss),None if miss=='—' else F(miss),F(false))
    assert len(table)==12
    for case in ('event','clear','artifact'):
        for p in P:
            data = report(case,p)
            for row in data['rows']:
                check_row(row,case,p)
            check_ranges(data)
            values = data['rows'][0]['panels']['common']['scores']['history']
            assert (values['brier'],values.get('miss'),values.get('recovery',values.get('false_alarm'))
                    ) == table[case,p]
            print('checked',case,p,'complete and all single deletions')
            if case=='event' and p==F(1,4):
                assert values['recovery']==F(13,32)
                for panel,prefix in [('common','history'),('fallback','fallback')]:
                    for metric in ('brier','miss','recovery'):
                        key = f'{prefix}-current/{metric}'
                        print(panel,key,data['contrasts'][panel][key])


if __name__=='__main__':
    main()
