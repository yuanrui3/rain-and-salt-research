"""O1ag. Fixed opportunities versus a denominator conditioned on publication."""
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import Camera, Prediction, extract
from audit_segment import review
from opportunities import Expected, Roster, coverage

MS = 10**6
S = 1000*MS
SOURCE, SEGMENT = 'synthetic-source', 'synthetic-segment'
PLAN = Roster(SOURCE, SEGMENT, tuple(Expected(i, i+100, i*S) for i in (1,2,3)))
N = tuple(Camera(i, i*S-9*MS, i*S-5*MS, i*S) for i in (1,2,3))
W = tuple(replace(r, frame=r.frame+100) for r in N)
M = tuple(Prediction(r.frame, r.frame+100, r.eof, r.logged, (.1,.2,.3,.4), False)
          for r in (N[0],N[2]))


def check(n=N, w=W, m=M, plan=PLAN):
    result = coverage(SOURCE, SEGMENT, n, w, m, plan)
    assert set(result) == {'inventory','narrow','wide','opportunities'}
    assert result['inventory']['models'] == len(m)
    for name, rows in (('narrow',n),('wide',w)):
        panel = result[name]
        assert sum(sum(d.values()) for d in panel.values()) == len(rows)
    data = result['opportunities']
    if plan is None:
        assert data is None
    else:
        expected = len(plan.rows)
        joint = data['joint']
        assert expected == data['scheduled'] == sum(sum(t.values()) for t in joint.values())
        assert joint['not_ready']['on_time'] == 0
        for name, rows in (('narrow',n),('wide',w)):
            view = data['views'][name]
            assert sum(view.values()) == expected
            assert expected-view['missing']+data['unscheduled'][name] == len(rows)
        assert expected-sum(t['absent'] for t in joint.values())+data['unscheduled']['models'] == len(m)
    return result


def refuse(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('malformed input was accepted')


def events():
    for key, rows in (('narrowRoadCameraState',N), ('wideRoadCameraState',W)):
        for cam in rows:
            payload = SimpleNamespace(frameId=cam.frame, timestampSof=cam.sof, timestampEof=cam.eof)
            yield SimpleNamespace(which=lambda k=key:k, logMonoTime=cam.logged,
                                  valid=cam.valid, **{key:payload})


def main():
    if not __debug__:
        raise RuntimeError('assertions required')
    a = check()
    broken = W[0], replace(W[1],valid=False), W[2]
    b = check(w=broken)
    assert a['inventory'] == b['inventory']
    assert a['inventory']['accepted'] == a['inventory']['models'] == 2
    assert a['wide']['unreferenced'] == dict(valid=1, invalid=0)
    assert b['wide']['unreferenced'] == dict(valid=0, invalid=1)
    for example, ready in ((a,3), (b,2)):
        joint = example['opportunities']['joint']
        assert sum(joint['ready'].values()) == ready
        assert joint['ready']['on_time'] == 2
        assert joint['not_ready']['absent'] == 3-ready
    assert b['opportunities']['views']['wide']['invalid'] == 1
    missing_middle = check(w=(W[0],W[2]))
    assert missing_middle['inventory'] == dict(a['inventory'],wide=2)
    missing = missing_middle['opportunities']
    assert missing['views']['wide']['missing'] == 1
    assert missing['joint'] == b['opportunities']['joint']
    print('two accepted of two models, camera coverage', a['opportunities']['joint'],
          b['opportunities']['joint'])
    no_model = check(m=())
    assert no_model['inventory']['accepted'] == 0
    assert no_model['opportunities']['joint']['ready']['absent'] == 3
    assert check((),(),())['opportunities']['joint']['not_ready']['absent'] == 3
    streaming = check(m=(),plan=None)
    assert streaming == coverage(SOURCE, SEGMENT, *extract(events()))
    assert streaming['wide']['unreferenced']['valid'] == 3
    refuse(lambda: review(events()))
    assert check(plan=None) == dict(a, opportunities=None)
    subset = check(plan=replace(PLAN,rows=PLAN.rows[1:2]))['opportunities']
    assert subset['unscheduled'] == dict(narrow=2,wide=2,models=2)
    assert subset['joint']['ready']['absent'] == 1

    def first(**fields):
        return (replace(W[0],**fields), *W[1:])

    for name, w in (('missing', W[1:]),
                    ('delayed', first(logged=S+1)),
                    ('future', first(sof=S-4*MS+1,eof=S+1,logged=S+1)),
                    ('invalid', first(sof=S-4*MS))):
        case = check(w=w)['opportunities']
        assert case['views']['wide'][name] == 1
        assert case['joint']['not_ready']['rejected'] == 1
        print(name, case['joint'])
    assert check(w=first(sof=S-19*MS)) == a
    skew = check(w=first(sof=S-19*MS-1))['opportunities']
    assert skew['skew_only'] == skew['joint']['not_ready']['rejected'] == 1
    pre = (replace(M[0],logged=S-1),M[1])
    late = (replace(M[0],logged=S+1),M[1])
    assert check(m=pre)['opportunities']['joint']['ready']['rejected'] == 1
    assert check(m=late)['opportunities']['joint']['ready']['accepted_late'] == 1
    assert check(w=first(logged=S+1),m=late)['opportunities']['joint']['not_ready']['accepted_late'] == 1
    assert check(m=(replace(M[0],valid=False),M[1]))['opportunities']['joint']['ready']['rejected'] == 1
    for v in (2, 2., float('nan')):
        invalid = check(m=(replace(M[0],lanes=(v,.2,.3,.4)),M[1]))
        assert invalid['inventory']['reasons_nonexclusive'] == {'lane_format':1}
        assert invalid['opportunities']['joint']['ready']['rejected'] == 1
    changed = check(m=(replace(M[0],extra=102),M[1]))['opportunities']
    assert changed['joint']['ready']['absent'] == 2 and changed['unscheduled']['models'] == 1
    assert check(m=(replace(M[0],lanes=(.9,)*4),M[1])) == a
    identical_ids = replace(PLAN, rows=tuple(replace(x, extra=x.main) for x in PLAN.rows))
    assert check(w=N, m=tuple(replace(x, extra=x.frame) for x in M), plan=identical_ids) == a
    print('skew, model timing, mismatched and equal IDs, valid lane intervention')

    for plan in (replace(PLAN,source='changed'), replace(PLAN,segment='changed'),
                 replace(PLAN,rows=()), replace(PLAN,rows=(None,)),
                 replace(PLAN,rows=(replace(PLAN.rows[0],main=True),)),
                 replace(PLAN,rows=(replace(PLAN.rows[0],deadline_ns=2*S),PLAN.rows[1]))):
        refuse(lambda: check(plan=plan))
    refuse(lambda: check(n=(N[0],replace(N[1],frame=1))))
    refuse(lambda: check(w=W[::-1]))
    refuse(lambda: check(m=(M[0],replace(M[1],extra=101))))
    refuse(lambda: check(n=(replace(N[0],frame=True),)))
    refuse(lambda: check(m=(replace(M[0],lanes=(2**2048,)*4),)))
    refuse(lambda: check(n=(replace(N[0],sof=0),)))
    refuse(lambda: check(w=(W[0],replace(W[1],logged=S))))
    print('ordering, binding, missing fields and types')


if __name__ == '__main__':
    main()
