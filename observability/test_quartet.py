"""Constructed schedules, contacts, visibility and mask transitions."""
from copy import deepcopy
from itertools import product
from quartet import audit
from test_validate import frame


def fixture():
    view = frame()
    actions = [(900, 'press'), (900, 'lift')]
    histories = [dict(history=key*64, weather=[(1200, a), (2400, b), (3600, 'calm')],
                      actions=actions) for key, a, b in [('a','rain','cold'), ('b','cold','rain')]]
    plan = dict(end_s=3600, reset='same-start', histories=histories,
                updates=[[3600], [1800, 3600]],
                locked={k:view[k] for k in ('camera','build','geometry','stage_mm','surface',
                                            'exposure_ev','light','shader')},
                sites={p['id']:p['xyz_m'] for p in view['anchors']})
    runs = []
    for s, h in product(range(2), repeat=2):
        f = frame()
        f['history'] = histories[h]['history']
        f['state'] = f['mask'] = str(1+len(runs))*64
        f['anchors'][0]['film'] = float(h == 0)
        record = dict(branch=h, schedule=s, reset=plan['reset'], observations=[],
                      updates=plan['updates'][s], frame=f,
                      actions=actions, weather=histories[h]['weather'])
        runs.append(deepcopy(record))
    return plan, runs


def reject(plan, runs, reason):
    try:
        audit(plan, runs)
    except ValueError as exc:
        assert str(exc) == reason, exc
        return
    raise AssertionError('accepted '+reason)


def run():
    p, r = fixture()
    expected = audit(p, r)
    assert expected['a'][1:] == ((1,0,1,0), True)
    assert expected['b'][1:] == ((0,0,0,0), True)
    assert all(not expected[k][2] for k in 'cde')
    r[2]['weather'][:1] = [(600, 'rain'), (1200, 'rain')]
    r[2]['frame']['anchors'].reverse()
    assert audit(p, r[::-1]) == expected
    # Same forcing, only the intervention changes between branches.
    p, r = fixture()
    for entry in (p['histories'][1], r[1], r[3]):
        entry['weather'] = p['histories'][0]['weather']
        entry['actions'] = []
    assert audit(p, r) == expected
    for bits in product((0., 1.), repeat=4):
        p, r = fixture()
        for cell, flag in zip(r, bits, strict=True):
            cell['frame']['anchors'][0]['film'] = flag
        assert audit(p, r)['a'][1:] == (bits, True)
    p, r = fixture()
    r[1]['frame']['anchors'][0]['sample'] = None
    gap = audit(p, r)['a']
    assert gap[0][1] == 'missing_sample' and gap[1] == (1,0,1,0) and not gap[2]
    reject(p, r[:-1], 'missing cell')
    reject(p, r + r[:1], 'cell identity')
    for field, value, reason in [
        ('reset', 'different', 'reset'),
        ('observations', [1800], 'additional observation'),
        ('updates', [1801, 3600], 'changed update times'),
        ('updates', [1800, 1800, 3600], 'update clock'),
        ('updates', [True, 3600], 'invalid tick'),
        ('actions', [(901,'press'), (901,'lift')], 'changed physical history'),
        ('actions', [(900,'lift'), (900,'press')], 'changed physical history'),
        ('actions', [(901,'press'), (900,'lift')], 'action time'),
        ('actions', [(3600,'press')], 'action time'),
        ('weather', r[1]['weather'], 'changed physical history'),
        ('weather', [(3600,'calm')], 'changed physical history'),
        ('weather', [(3500,'rain')], 'weather coverage'),
    ]:
        p, r = fixture()
        r[2][field] = value
        reject(p, r, reason)
    for field, value, reason in [
        ('light', '7'*64, 'registration or rendering changed'),
        ('exposure_ev', 1, 'registration or rendering changed'),
        ('history', 'b'*64, 'history identifier'),
        ('time_s', 3601, 'assessment time'),
    ]:
        p, r = fixture()
        r[0]['frame'][field] = value
        reject(p, r, reason)
    p, r = fixture()
    r[0]['frame']['anchors'].pop()
    reject(p, r, 'anchor identities')
    p, r = fixture()
    p['sites']['a'][0] = 2
    reject(p, r, 'anchor position')
    p, r = fixture()
    for cell in r:
        cell['frame']['camera']['size'][0] += 1
    reject(p, r, 'registration or rendering changed')
    print('PASS all 16 binary mask patterns, missing sample and schedule/registration faults')


if __name__ == '__main__':
    run()
