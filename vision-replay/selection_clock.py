"""Offline selection provenance. Compare role-bound camera receipts in integer ns."""
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Optional
sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import Camera, Prediction, audit


@dataclass(frozen=True)
class View:
    role: str
    stream: str
    camera: Camera


@dataclass(frozen=True)
class Choice:
    source: str
    segment: str
    narrow: View
    wide: View
    method: str
    identified_ns: int
    ordinal: Optional[int] = None
    message: Optional[Prediction] = None


@dataclass(frozen=True)
class Timing:
    narrow: str
    wide: str
    selection_late: bool
    evidence_ns: int
    wait_ns: int


def _name(value):
    return type(value) is str and bool(value.strip())


def _id(value):
    return type(value) is int and value >= 0


def _clock(value):
    return type(value) is int and value > 0


def _view(view, role):
    if (type(view) is not View or type(view.role) is not str or view.role != role
            or not _name(view.stream)):
        raise ValueError('expected a named stream in its declared camera role')
    v = view.camera
    if (type(v) is not Camera or v.valid is not True or not _id(v.frame)
            or not all(_clock(t) for t in (v.sof, v.eof, v.logged))
            or not v.sof <= v.eof <= v.logged):
        raise ValueError('invalid camera receipt')
    return v


def _identity(row):
    if (type(row) is not Choice or not _name(row.source) or not _name(row.segment)
            or not _name(row.method) or not _clock(row.identified_ns)):
        raise ValueError('missing recording or selection provenance')
    a, b = _view(row.narrow, 'narrow'), _view(row.wide, 'wide')
    if row.narrow.stream == row.wide.stream or abs(a.sof-b.sof) > 10_000_000:
        raise ValueError('camera roles or skew')
    key = (row.source, row.segment, row.narrow, row.wide, row.method, row.identified_ns)
    m = row.message
    if row.method == 'independent':
        if row.ordinal is not None or m is not None:
            raise ValueError('independent choice cannot require a model message')
        return key
    if (row.method != 'model' or type(m) is not Prediction or not _id(row.ordinal)
            or not _id(m.frame) or not _id(m.extra) or type(m.big) is not bool
            or m.valid is not True or not _clock(m.eof) or not _clock(m.logged)
            or row.identified_ns < m.logged or type(m.lanes) is not tuple
            or any(type(x) not in (int, float) or not 0 <= x <= 1 for x in m.lanes)):
        raise ValueError('invalid selecting message')
    # Check each camera against model publication, even at a later study cutoff.
    if audit([a], [b], [m])['accepted'] != 1:
        raise ValueError('incompatible selected pair')
    # Validate lane-vector format. Its values do not determine camera identity.
    return key + (row.ordinal, m.frame, m.extra, m.eof, m.logged, m.big, m.valid)


def _window(rows):
    if type(rows) is not tuple or not rows:
        raise ValueError('nonempty ordered tuple required')
    identities = tuple(_identity(row) for row in rows)
    for prev, row in zip(rows, rows[1:]):
        if (prev.source, prev.segment, prev.method) != (row.source, row.segment, row.method):
            raise ValueError('mixed source, segment or selection methods')
        if prev.identified_ns >= row.identified_ns:
            raise ValueError('unordered selection receipts')
        for old, new in ((prev.narrow, row.narrow), (prev.wide, row.wide)):
            if old.stream != new.stream or any(
                    getattr(new.camera, attr) <= getattr(old.camera, attr)
                    for attr in ('frame', 'sof', 'eof', 'logged')):
                raise ValueError('changed stream, repeated ID or unordered camera clocks')
        if row.method == 'model' and (prev.ordinal >= row.ordinal
                or prev.message.logged >= row.message.logged or prev.message.big != row.message.big):
            raise ValueError('model reset or variant change')
    return identities


def inspect_choices(expected, observed, cutoff_ns):
    """The caller must independently establish the recipe and decision cutoff."""
    if not _clock(cutoff_ns) or _window(expected) != _window(observed):
        raise ValueError('cutoff or selected receipt mismatch')
    def status(v):
        if v.eof > cutoff_ns:
            return 'future'
        return 'delayed' if v.logged > cutoff_ns else 'available'
    out = []
    for row in observed:
        a, b = row.narrow.camera, row.wide.camera
        latest = max(a.logged, b.logged, row.identified_ns)
        out.append(Timing(status(a), status(b), row.identified_ns > cutoff_ns,
                          latest, max(0, latest-cutoff_ns)))
    return tuple(out)
