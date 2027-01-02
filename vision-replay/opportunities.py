"""Retrospective camera and model coverage. No implicit pairing, scores or I/O."""
from dataclasses import dataclass
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import Camera, Prediction, audit


@dataclass(frozen=True)
class Expected:
    main: int
    extra: int
    deadline_ns: int


@dataclass(frozen=True)
class Roster:
    source: str
    segment: str
    rows: tuple


def _name(x):
    return type(x) is str and bool(x.strip())


def _id(x):
    return type(x) is int and x >= 0


def _clock(x):
    return type(x) is int and x > 0


def _ordered(rows, fields):
    for before, after in zip(rows, rows[1:]):
        if any(getattr(before, f) >= getattr(after, f) for f in fields):
            raise ValueError('stream or roster out of order')


def _stream(rows, kind):
    rows = tuple(rows)
    for r in rows:
        if (type(r) is not kind or not _id(r.frame) or type(r.valid) is not bool
                or not _clock(r.eof) or not _clock(r.logged)):
            raise ValueError('malformed record')
        if kind is Camera:
            if not _clock(r.sof):
                raise ValueError('camera clock')
        else:
            if (not _id(r.extra) or type(r.big) is not bool or type(r.lanes) is not tuple
                    or any(type(v) not in (int, float) for v in r.lanes)):
                raise ValueError('model metadata')
            # audit checks the actual range and finiteness. Refuse numbers that
            # cannot even be passed to its floating-point format check.
            try:
                for v in r.lanes:
                    float(v)
            except OverflowError as exc:
                raise ValueError('unrepresentable number') from exc
    _ordered(rows, ('frame', 'eof', 'logged', 'sof' if kind is Camera else 'extra'))
    return rows


def _valid(r):
    return r.valid and r.sof <= r.eof <= r.logged


def _camera_panel(rows, references):
    names = ('referenced', 'unreferenced')
    panel = {k: dict(valid=0, invalid=0) for k in names}
    for r in rows:
        group = names[0 if r.frame in references else 1]
        panel[group]['valid' if _valid(r) else 'invalid'] += 1
    return panel


def _state(cam, cutoff):
    if cam is None:
        return 'missing'
    if not _valid(cam):
        return 'invalid'
    if cam.eof > cutoff:
        return 'future'
    return 'delayed' if cam.logged > cutoff else 'available'


def coverage(source, segment, narrow, wide, models, roster=None):
    """Supply one full segment in verified role order and an optional independent roster."""
    if not _name(source) or not _name(segment):
        raise ValueError('recording identity')
    n, w, m = _stream(narrow, Camera), _stream(wide, Camera), _stream(models, Prediction)
    inventory = audit(n, w, m)
    report = dict(inventory=inventory, narrow=_camera_panel(n, {x.frame for x in m}),
                  wide=_camera_panel(w, {x.extra for x in m}), opportunities=None)
    if roster is None:
        return report
    if (type(roster) is not Roster or not _name(roster.source) or not _name(roster.segment)
            or (source, segment) != (roster.source, roster.segment)
            or type(roster.rows) is not tuple or not roster.rows):
        raise ValueError('unmatched or empty roster')
    for row in roster.rows:
        if (type(row) is not Expected or not _id(row.main) or not _id(row.extra)
                or not _clock(row.deadline_ns)):
            raise ValueError('malformed expectation')
    _ordered(roster.rows, ('main', 'extra', 'deadline_ns'))
    ni, wi = {r.frame:r for r in n}, {r.frame:r for r in w}
    mi = {(r.frame, r.extra):r for r in m}
    states = ('missing', 'invalid', 'future', 'delayed', 'available')
    views = {v:dict.fromkeys(states, 0) for v in ('narrow', 'wide')}
    outcomes = ('absent', 'rejected', 'accepted_late', 'on_time')
    table = {k:dict.fromkeys(outcomes, 0) for k in ('ready', 'not_ready')}
    skew_only = 0
    for row in roster.rows:
        a, b = ni.get(row.main), wi.get(row.extra)
        msg = mi.get((row.main, row.extra))
        sa, sb = _state(a, row.deadline_ns), _state(b, row.deadline_ns)
        views['narrow'][sa] += 1
        views['wide'][sb] += 1
        ready = sa == sb == 'available'
        if ready and abs(a.sof-b.sof) > 10_000_000:
            skew_only += 1
            ready = False
        status = 'absent'
        if msg is not None:
            if a is None or b is None or not audit((a,), (b,), (msg,))['accepted']:
                status = 'rejected'
            else:
                status = 'accepted_late' if msg.logged > row.deadline_ns else 'on_time'
        if status == 'on_time' and not ready:
            raise ValueError('model available without both camera inputs')
        table['ready' if ready else 'not_ready'][status] += 1
    extra = dict(narrow=len(ni.keys()-{r.main for r in roster.rows}),
                 wide=len(wi.keys()-{r.extra for r in roster.rows}),
                 models=len(mi.keys()-{(r.main,r.extra) for r in roster.rows}))
    report['opportunities'] = dict(scheduled=len(roster.rows), views=views, joint=table,
                                   skew_only=skew_only, unscheduled=extra)
    return report
