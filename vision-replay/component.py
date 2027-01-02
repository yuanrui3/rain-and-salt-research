"""Offline glass-label sensitivity with an independently supplied component roster."""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from label_join import Capture
from review_pair import inventory
from support import Key, Schedule, WIDTH, aligned
from unknown import sensitivity


@dataclass(frozen=True)
class Segment:
    component: str
    source: str
    schedule: Schedule
    keys: tuple


def _name(s):
    if type(s) is not str or not s.strip():
        raise ValueError('expected a nonempty name')
    return s


def _roster(segments):
    if type(segments) is not tuple or not segments:
        raise ValueError('a sealed roster is required')
    groups, entries, ticks = {}, {}, set()
    # A camera may restart its frame counter between segments. Require
    # one common acquisition clock per source and reject duplicate exposures.
    captured = set()
    for block in segments:
        if type(block) is not Segment or type(block.schedule) is not Schedule:
            raise ValueError('segment and schedule required')
        source, group = _name(block.source), _name(block.component)
        if groups.setdefault(source, group) != group:
            raise ValueError('a source must stay in one component')
        schedule = block.schedule
        ident = source, _name(schedule.segment)
        if (ident in entries or schedule.excluded or type(block.keys) is not tuple
                or len(block.keys) != schedule.count):
            raise ValueError('repeated segment or incomplete schedule')
        prev = None
        for k, expected in zip(block.keys, schedule.keys(), strict=True):
            if type(k) is not Key:
                raise ValueError('key required')
            k.validate()
            if (k.segment, k.tick) != expected or (source, k.tick) in ticks:
                raise ValueError('changed schedule or overlapping source slots')
            ticks.add((source, k.tick))
            v = k.image
            if v is None:
                continue
            if prev and any(getattr(v, n) <= getattr(prev, n) for n in vars(v)):
                raise ValueError('non-increasing capture or message')
            prev = v
            for camera, start, end in (('main', v.main_start, v.main_end),
                                       ('wide', v.wide_start, v.wide_end)):
                image = source, camera, start, end
                if image in captured:
                    raise ValueError('reused exposure')
                captured.add(image)
        entries[ident] = block
    ordered = sorted(ticks)
    for (x, at), (y, later) in zip(ordered, ordered[1:]):
        if x == y and later - at < WIDTH:
            raise ValueError('overlapping source slots')
    return entries


def compare(segments, first, second, candidate, comparator):
    """Panels have (Capture, Review) rows. Arm rows are (component, source, Key, p)."""
    entries = _roster(segments)

    def panel(rows):
        table = defaultdict(list)
        for capture, review in rows:
            if type(capture) is not Capture:
                raise ValueError('expected a capture receipt')
            capture.validate()
            name = capture.source, capture.segment
            if name not in entries:
                raise ValueError('unregistered capture')
            table[name].append((capture, review))
        return table

    def forecasts(rows):
        table = defaultdict(list)
        for group, source, k, p in rows:
            if type(k) is not Key:
                raise ValueError('expected a replay key')
            k.validate()
            name = _name(source), k.segment
            if name not in entries or _name(group) != entries[name].component:
                raise ValueError('unregistered or regrouped forecast')
            table[name].append((k, p))
        return table

    x, y = panel(first), panel(second)
    a, b = forecasts(candidate), forecasts(comparator)
    roster, left, right, labels = [], [], [], []
    for name, segment in entries.items():
        keys = segment.keys
        reviewed = inventory(segment.source, keys, x[name], y[name])
        p, q = aligned(keys, a[name]), aligned(keys, b[name])
        for (key, assessment), u, v in zip(reviewed, p, q, strict=True):
            # Only after the original full-key joins, use a unique roster index.
            slot = segment.component, str(len(roster))
            roster.append((slot, key.status == 'ready'))
            left.append((slot, u))
            right.append((slot, v))
            labels.append((slot, assessment.glass))
    return sensitivity(roster, left, right, labels)
