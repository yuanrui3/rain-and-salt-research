"""Generate and independently check fixed-size partitions of the same storm pairs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'deletion'))
import refit as base


def groups():
    _, events = base.study.obs.pond.generate('train')
    keys = [(int(e[3, 2]), bool(e[1, 3] < 0)) for e in events[::2]
            if e[3, 2] in (1440, 1920, 2400, 2880, 3360)]
    assert len(keys) == 164 and len(set(keys)) == 10
    return keys


def rank_key(k, i):
    return (sha256(f'rain-fold-{k}-{i}'.encode('ascii')).digest(), i)


def membership(k, strata):
    labels = np.full(len(strata), -1, dtype=int)
    for group in sorted(set(strata)):
        ids = [i for i, val in enumerate(strata) if val == group]
        if k:
            ids.sort(key=lambda i: rank_key(k, i))
        labels[ids] = np.arange(len(ids)) % 4
    return labels


def verify(k, strata, labels, original):
    assert Counter(zip(strata, labels, strict=True)) == Counter(zip(strata, original, strict=True))
    assert list(np.bincount(labels)) == [45, 42, 39, 38]
    keys = [(sha256(('rain-fold-%d-%d' % (k, j)).encode()).hexdigest(), j)
            if k else ('', j) for j in range(len(strata))]
    for i, s in enumerate(strata):
        rank = sum(t == s and keys[j] < keys[i] for j, t in enumerate(strata))
        assert labels[i] == rank % 4, (k, i)


def assignments():
    strata = groups()
    original = base.group_ids()
    seen = set()
    for k in range(33):
        labels = membership(k, strata)
        verify(k, strata, labels, original)
        digest = sha256(labels.astype('uint8').tobytes()).hexdigest()
        assert digest not in seen
        seen.add(digest)
        yield k, labels, digest
    assert len(seen) == 33
