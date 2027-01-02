"""O1af. Handwritten expectations for role binding and selection availability."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import Camera, Prediction
from selection_clock import Choice, Timing, View, inspect_choices

MS = 1_000_000
C = 2_000_000_000


def pair(t=C, extra=10, step=0):
    def view(role, tag, frame):
        return View(role, tag, Camera(frame+step, t-9*MS, t-5*MS, t))
    return Choice('source', 'segment', view('narrow', 'lens-a', 10),
                  view('wide', 'lens-b', extra), 'independent', t)


def model(row, lag=1, ordinal=0):
    a, b = row.narrow.camera, row.wide.camera
    when = row.identified_ns + lag
    msg = Prediction(a.frame, b.frame, a.eof, when, (.1, .2, .3, .4), False)
    return replace(row, method='model', message=msg, identified_ns=when, ordinal=ordinal)


def change(row, role, **fields):
    view = getattr(row, role)
    return replace(row, **{role: replace(view, camera=replace(view.camera, **fields))})


def check(name, rows, want, cutoff=C, actual=None):
    got = inspect_choices(rows, rows if actual is None else actual, cutoff)
    assert got == want, (name, got, want)
    print(name, *got)


def reject(name, rows, actual=None, cutoff=C):
    try:
        inspect_choices(rows, rows if actual is None else actual, cutoff)
    except ValueError as exc:
        print(name, 'refused', exc)
        return
    raise AssertionError(name)


def main():
    if not __debug__:
        raise RuntimeError('checks require assertions')
    ok = 'available'
    base = Timing(ok, ok, False, C, 0)
    late = Timing(ok, ok, True, C+1, 1)
    for extra in (10, 90):
        x = pair(extra=extra)
        check(f'independent IDs 10/{extra}', (x,), (base,))
        check(f'model IDs 10/{extra}', (model(x),), (late,))
    x = pair()
    y = model(x)
    check('independent later', (replace(x, identified_ns=C+1),), (late,))
    check('model tie', (model(x, 0),), (base,))
    check('model 55 ms', (model(x, 55*MS),), (Timing(ok, ok, True, C+55*MS, 55*MS),))
    check('decision after message', (replace(model(x, 0), identified_ns=C+1),), (late,))
    check('lane values irrelevant to choice', (y,), (late,),
          actual=(replace(y, message=replace(y.message, lanes=(0.,)*4)),))
    assert (C+1)//MS == C//MS
    print('whole millisecond comparison misses 1 ns')
    for role, delayed, future in (
        ('narrow', ('delayed', ok), ('future', ok)),
        ('wide', (ok, 'delayed'), (ok, 'future')),
    ):
        check(role+' late', (change(x, role, logged=C+1),),
              (Timing(*delayed, False, C+1, 1),))
        check(role+' future', (change(x, role, sof=C-4*MS+1, eof=C+1, logged=C+1),),
              (Timing(*future, False, C+1, 1),))
        reject(role+' after model', (change(y, role, logged=C+2),), cutoff=C+3)
    high = 2**60
    check('high clock', (model(pair(high)),), (Timing(ok, ok, True, high+1, 1),), high)
    second = pair(C+50*MS, step=1)
    later = model(second, ordinal=1)
    check('ordered independent', (x, second), (base, Timing(ok, ok, False, C+50*MS, 0)), C+50*MS)
    check('ordered model', (y, later), (Timing(ok, ok, False, C+1, 0),
          Timing(ok, ok, True, C+50*MS+1, 1)), C+50*MS)
    check('10 ms skew', (change(x, 'wide', sof=C-19*MS),), (base,))
    for reason, row in (
        ('stream exchange', replace(y, narrow=replace(y.narrow, stream='lens-b'),
                                    wide=replace(y.wide, stream='lens-a'))),
        ('source', replace(y, source='other')), ('segment', replace(y, segment='other')),
        ('camera time', change(y, 'wide', logged=C-1)),
        ('selection time', replace(y, identified_ns=C+2)),
        ('frame and extra', model(pair(extra=11))),
        ('ordinal', replace(y, ordinal=1)),
        ('variant', replace(y, message=replace(y.message, big=True))),
        ('method', replace(x, identified_ns=C+1)),
    ):
        # Prove each altered row is individually admissible before comparing identities.
        check('single '+reason, (row,), (Timing(ok, ok, False, row.identified_ns, 0),), C+2)
        reject('mismatch '+reason, (y,), (row,))
    for reason, row in (
        ('roles reversed', replace(x, narrow=x.wide, wide=x.narrow)),
        ('same stream', replace(x, narrow=replace(x.narrow, stream='lens-b'))),
        ('missing camera', replace(x, wide=None)),
        ('invalid camera', change(x, 'narrow', valid=False)),
        ('bad skew', change(x, 'wide', sof=C-19*MS-1)),
        ('unknown method', replace(x, method='unknown')),
        ('missing source', replace(x, source=' ')),
        ('missing selection', replace(x, identified_ns=None)),
        ('missing model', replace(y, message=None)),
        ('false independence', replace(y, method='independent')),
        ('before model', replace(y, identified_ns=C)),
        ('invalid model', replace(y, message=replace(y.message, valid=False))),
        ('unmatched extra', replace(y, message=replace(y.message, extra=11))),
        ('main end', replace(y, message=replace(y.message, eof=C-1))),
        ('invalid lanes', replace(y, message=replace(y.message, lanes=(0.,)*3))),
        ('boolean frame', change(x, 'wide', frame=True)),
        ('boolean start', change(x, 'narrow', sof=True)),
        ('boolean selection', replace(x, identified_ns=True)),
        ('boolean ordinal', replace(y, ordinal=False)),
    ):
        reject(reason, (row,))
    reject('boolean cutoff', (x,), cutoff=True)
    reject('empty history', ())
    reject('missing later receipt', (x, second), (x,))
    reject('repeated pair', (x, x))
    reject('reversed', (second, x))
    reject('selection tie', (x, replace(second, identified_ns=C)))
    reject('selection reversed', (x, replace(second, identified_ns=C-1)))
    reject('delayed model selection reversed', (replace(y, identified_ns=C+51*MS), later))
    reject('backwards log', (change(x, 'narrow', logged=C+51*MS), second))
    reject('mixed streams', (x, replace(second, wide=replace(second.wide, stream='other'))))
    reject('reset ordinal', (y, replace(later, ordinal=0)))
    reject('variant switch', (y, replace(later, message=replace(later.message, big=True))))


if __name__ == '__main__':
    main()
