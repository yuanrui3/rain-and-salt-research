"""Reproduce the signed repair comparison after the design release."""
from pathlib import Path
import sys
import numpy as np
from summary import summarize
from verify_summary import verify
from trace_check import matched

ROOT = Path(__file__).resolve().parents[1]


def select(start,events):
    if start.shape!=(1024,2) or events.shape!=(1024,5,11):
        raise ValueError('training batch shape')
    seconds = events[:,3,2]
    np.testing.assert_array_equal(seconds[::2],seconds[1::2])
    durations = (1440,1920,2400,2880,3360)
    keep = np.isin(seconds,durations)
    initial,blocks = start[keep].copy(),events[keep,:4].copy()
    matched(initial,blocks)
    indices = []
    for duration,count in zip(durations,(38,33,43,25,25),strict=True):
        positions = np.flatnonzero(blocks[:,3,2]==duration)
        if len(positions)!=2*count:
            raise ValueError('duration counts')
        indices.extend(positions[:2].tolist()+positions[-2:].tolist())
    return initial,blocks,indices


def run():
    sys.path.insert(0,str(ROOT))
    from shelter import check as surface
    from transition import rollout
    from integration.audit import propagate
    initial,blocks,indices = select(*rollout.generate('train'))
    text = summarize(surface,rollout.advance,propagate,initial,blocks,indices)
    verify(text,(ROOT/'penalties/weather.txt').read_text())
    print(text,end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
