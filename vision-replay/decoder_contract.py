"""Offline field comparison for two injected decoders. No file, data or vehicle access."""
from collections.abc import Mapping, Set
from math import isfinite
from pathlib import Path
import sys
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import extract
from reader_agreement import KINDS


def _uint(value, width):
    # Do not coerce. A Boolean can equal an integer and a float can lose a clock tick.
    if type(value) is not int or not 0 <= value < (1 << width):
        raise ValueError('expected unsigned integer in schema range')
    return value


def _flag(value):
    if type(value) is not bool:
        raise ValueError('expected Boolean flag')
    return value


def _vector(values):
    # Reject accidental text, binary or unordered inputs before tuple conversion.
    if isinstance(values, (str,bytes,bytearray,memoryview,Mapping,Set)):
        raise ValueError('expected an ordered numeric vector')
    return values


def _lane_summary(values):
    count = 0
    in_range = True
    for x in values:
        if type(x) not in (int, float):
            raise ValueError('expected numeric lane entries')
        count += 1
        if not 0 <= x <= 1 or not isfinite(x):
            in_range = False
    return count, in_range


def _reference(events):
    """Read selected fields from the source events in their supplied order."""
    for event in events:
        name = event.which()
        if name not in KINDS:
            continue
        record = getattr(event,name)
        stamp = _uint(event.logMonoTime,64)
        start = (KINDS.index(name), _uint(record.frameId,32), _uint(record.timestampEof,64),
                 stamp, _flag(event.valid))
        if name == 'modelV2':
            yield start + (_uint(record.frameIdExtra,32), _flag(record.big),
                           *_lane_summary(_vector(record.laneLineProbs)))
        else:
            yield start + (_uint(record.timestampSof,64),)


def _candidate(events):
    """Keep the selected order separately from the existing demultiplexer."""
    order = []
    def observe():
        for event in events:
            name = event.which()
            if name in KINDS:
                order.append(KINDS.index(name))
                if name == 'modelV2':
                    _vector(event.modelV2.laneLineProbs)
            yield event

    streams = extract(observe())
    pos = [0,0,0]
    for k in order:
        if pos[k] >= len(streams[k]):
            raise ValueError('stream and event order disagree')
        row = streams[k][pos[k]]
        pos[k] += 1
        fields = (k, _uint(row.frame,32), _uint(row.eof,64), _uint(row.logged,64),
                  _flag(row.valid))
        if k == 2:
            yield fields + (_uint(row.extra,32), _flag(row.big), *_lane_summary(row.lanes))
        else:
            yield fields + (_uint(row.sof,64),)
    if pos != [len(s) for s in streams]:
        raise ValueError('unaccounted events')


def compare_strict(data, decode_reference, decode_candidate):
    """Compare representations. No usable-window or lane-accuracy judgement."""
    if type(data) is not bytes or not data:
        raise ValueError('nonempty bytes required')
    with warnings.catch_warnings():
        warnings.simplefilter('error', RuntimeWarning)
        first = tuple(_reference(decode_reference(data)))
        second = tuple(_candidate(decode_candidate(data)))
    summary = {}
    for k,key in enumerate(('narrow','wide','model')):
        a = tuple(row for row in first if row[0]==k)
        b = tuple(row for row in second if row[0]==k)
        if not a or not b:
            raise ValueError('incomplete decoder coverage')
        summary[key] = dict(reference=len(a),candidate=len(b),equal=a==b)
    summary['per_stream_equal'] = all(x['equal'] for x in summary.values())
    summary['kind_order_equal'] = tuple(row[0] for row in first) == tuple(row[0] for row in second)
    summary['interleaved_equal'] = first == second
    return summary
