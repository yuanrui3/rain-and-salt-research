"""Join private recovery inputs to an independently sealed event roster, offline."""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from component import Segment, _roster
from recovery_words import event, tally


@dataclass(frozen=True)
class Window:
    block: Segment
    left: int
    right: int
    end: int
    limits: tuple


@dataclass(frozen=True)
class Packet:
    source: str
    segment: str
    first: tuple
    second: tuple
    candidate: tuple
    comparator: tuple


def _forecasts(block, rows):
    for group, source, key, score in rows:
        if (type(group) is not str or type(source) is not str
                or group != block.component or source != block.source):
            raise ValueError('changed component or source in forecast')
        yield key, score


def batch(windows, packets):
    """One transition per registered segment. Preserve input order from windows."""
    if (type(windows) is not tuple or not windows or any(type(w) is not Window for w in windows)):
        raise ValueError('expected sealed windows')
    registry = _roster(tuple(w.block for w in windows))
    inputs = {}
    for packet in packets:
        if (type(packet) is not Packet or type(packet.source) is not str
                or type(packet.segment) is not str):
            raise ValueError('expected source and segment')
        name = (packet.source,packet.segment)
        if name not in registry or name in inputs:
            raise ValueError('unregistered or repeated event')
        inputs[name] = packet
    if inputs.keys() != registry.keys():
        raise ValueError('missing event')
    events, groups = [], defaultdict(list)
    for w in windows:
        block = w.block
        if (type(w.limits) is not tuple or len(w.limits)!=2
                or any(type(t) is not int or t<0 for t in w.limits)):
            raise ValueError('missing or invalid exposure bounds')
        p = inputs[block.source,block.schedule.segment]
        panel, item = event(block.source,block.schedule,block.keys,p.first,p.second,
                            _forecasts(block,p.candidate),_forecasts(block,p.comparator),
                            w.left,w.right,w.end,limits=w.limits)
        events.append((w,panel,item))
        groups[block.component].append(item)
    return tuple(events), {name:tally(rows) for name,rows in groups.items()}
