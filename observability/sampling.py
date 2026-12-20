"""Compare declared sampling measures on registered sites and calibrated clocks."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q


@dataclass(frozen=True)
class Tap:
    site: str
    start: int
    stop: int
    weight: int


@dataclass(frozen=True)
class Reading:
    run: str
    surface: str
    clock: str
    quantity: str
    taps: tuple[Tap, ...]


@dataclass(frozen=True)
class Match:
    source_id: str
    group: str
    split: str
    reference: Reading
    predictions: tuple[tuple[str, Reading], ...]


def name(x):
    if type(x) is not str or not x or x.strip() != x:
        raise ValueError("expected a nonempty canonical identifier")
    return x


def validate(reading):
    if not isinstance(reading, Reading):
        raise ValueError("missing measurement")
    identity = tuple(map(name, (reading.run, reading.surface, reading.clock, reading.quantity)))
    if type(reading.taps) is not tuple or not reading.taps:
        raise ValueError("missing support")
    seen = set()
    for t in reading.taps:
        if not isinstance(t, Tap) or any(type(n) is not int for n in (t.start, t.stop, t.weight)):
            raise ValueError("use integer ticks and integer weights")
        key = name(t.site), t.start, t.stop
        if t.start > t.stop or t.weight <= 0 or key in seen:
            raise ValueError("invalid interval, weight or duplicate tap")
        seen.add(key)
    return identity


def distance(a, b):
    """Exact total variation. A zero duration is a point mass."""
    if validate(a) != validate(b):
        raise ValueError("different acquisition, surface, clock or quantity")
    points = defaultdict(Q)
    changes = defaultdict(lambda: defaultdict(Q))
    for sign, reading in ((1, a), (-1, b)):
        total = sum(t.weight for t in reading.taps)
        for t in reading.taps:
            mass = Q(sign*t.weight, total)
            if t.start == t.stop:
                points[t.site, t.start] += mass
            else:
                density = mass/(t.stop-t.start)
                changes[t.site][t.start] += density
                changes[t.site][t.stop] -= density
    variation = sum(map(abs, points.values()), Q(0))
    for events in changes.values():
        last = min(events)
        density = Q(0)
        for tick in sorted(events):
            variation += abs(density)*(tick-last)
            density += events[tick]
            last = tick
        assert density == 0
    assert 0 <= variation <= 2
    return variation/2


def audit(batch):
    """Return one row of discrepancies per source. Retain mismatches."""
    results, groups, runs = {}, {}, {}
    roster = None
    for m in batch:
        if not isinstance(m, Match):
            raise ValueError("expected a Match")
        source, group = name(m.source_id), name(m.group)
        if source in results:
            raise ValueError("repeated source observation")
        if m.split not in ("fit", "validation", "test"):
            raise ValueError("unknown split")
        if groups.setdefault(group, m.split) != m.split:
            raise ValueError("split group")
        run = validate(m.reference)[0]
        if runs.setdefault(run, group) != group:
            raise ValueError("run assigned to different groups")
        if type(m.predictions) is not tuple or not m.predictions:
            raise ValueError("missing predictions")
        errors = {}
        for entry in m.predictions:
            if type(entry) is not tuple or len(entry) != 2:
                raise ValueError("expected a method and reading")
            method, estimate = entry
            if name(method) in errors:
                raise ValueError("repeated method")
            errors[method] = distance(m.reference, estimate)
        if roster is None:
            roster = set(errors)
        elif roster != set(errors):
            raise ValueError("incomplete method roster")
        results[source] = errors
    if not results:
        raise ValueError("empty batch")
    return results
