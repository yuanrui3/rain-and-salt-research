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


def partition(*readings):
    """Joint masses on points and constant-density pieces, one column per reading."""
    if not readings or len({validate(r) for r in readings}) != 1:
        raise ValueError("expected the same acquisition, surface, clock and quantity")
    def zeros():
        return [Q(0)]*len(readings)
    points = defaultdict(zeros)
    changes = defaultdict(lambda: defaultdict(zeros))
    for j, reading in enumerate(readings):
        total = sum(t.weight for t in reading.taps)
        for t in reading.taps:
            mass = Q(t.weight, total)
            if t.start == t.stop:
                points[t.site, t.start][j] += mass
            else:
                density = mass/(t.stop-t.start)
                changes[t.site][t.start][j] += density
                changes[t.site][t.stop][j] -= density
    for point in points.values():
        yield tuple(point)
    for events in changes.values():
        last = min(events)
        rates = zeros()
        for tick in sorted(events):
            if any(rates):
                yield tuple(rate*(tick-last) for rate in rates)
            rates = [x+y for x, y in zip(rates, events[tick], strict=True)]
            assert min(rates) >= 0
            last = tick
        assert not any(rates)


def distance(a, b):
    """Exact total variation. A zero duration is a point mass."""
    variation = sum((abs(x-y) for x, y in partition(a, b)), Q(0))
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
