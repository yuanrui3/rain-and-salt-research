"""Additional storage check by reverse packing and direct boundary weather replay."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np


def scan(buckets,reverse=False):
    splits = []
    seen = set()
    for q,keys in (reversed(buckets) if reverse else buckets):
        if not seen.isdisjoint(keys):
            splits.append(q+1 if reverse else q)
            seen.clear()
        seen.update(keys)
    return splits[::-1] if reverse else splits


def prepare(events,m):
    buckets = []
    last = 0
    for lo,hi,keys in sorted(events):
        q = int(m*hi)
        assert last<lo<=hi<1 and q<lo*m<=hi*m<q+1
        last = hi
        if not buckets or q!=buckets[-1][0]:
            buckets.append((q,set()))
        active = buckets[-1][1]
        if not active.isdisjoint(keys):
            return None
        active.update(keys)
    forward = scan(buckets)
    assert len(forward)==len(scan(buckets,True))
    return forward


def direct():
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0,str(root/'forecast-branch'))
    from score import branch,constants
    from audit_branch import pack
    from effective_trace_audit import lookup
    times = range(0,7201,10)
    m = 2**32-1
    events = []
    for air in (2,3,4):
        _,chain = branch(air)
        events.extend((lo,hi,[(air,k) for k in indices]) for lo,hi,indices in chain)
    assert len(events)==243031
    splits = prepare(events,m)
    if splits is None:
        return 'collision',None
    n = len(splits)+1
    if n>45247:
        return 'capacity',n
    expected = {air:[set() for i in range(n)] for air in (2,3,4)}
    from bisect import bisect_left
    for lo,hi,keys in events:
        j = bisect_left(splits,hi*m)
        for air,k in keys:
            assert k not in expected[air][j]
            expected[air][j].add(k)
    table = lookup()
    peaks = {}
    edges = [0,*splits,m]
    for air,rows in expected.items():
        rates = constants(air,times)
        for i in range(0,n,64):
            pairs,_ = pack(rates,times,[Q(x,m) for x in edges[i:i+65]])
            labels = table[pairs[...,0]*256+pairs[...,1]]
            for t,row in enumerate(labels[1:]!=labels[:-1]):
                assert set(np.flatnonzero(row))==rows[i+t]
        peaks[air] = max(map(len,rows))
    return 'fits',(n,peaks)


def validate(text,result):
    status,value = result
    if status=='collision':
        assert 'The interval is empty.' in text and 'No endpoint table was evaluated.' in text
    elif status=='capacity':
        assert f'needs {value:,} records, exceeding 45,247.' in text
    else:
        assert status=='fits'
        count,peaks = value
        assert f'needs {count:,} records.' in text
        assert f'use {4*(count-1):,} shared bytes' in text
        for m,v in peaks.items():
            assert f'{v:,} at −{m} °C' in text


if __name__=='__main__':
    validate(Path(__file__).with_name('Results.md').read_text(),direct())
    print('PASS reverse packing and direct weather replay for eligible boundaries')
