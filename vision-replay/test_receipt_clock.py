"""Compare a hand-derived receipt table with the study's association filter."""
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import Camera, Prediction, audit
from receipt_clock import selected

MS = 1_000_000
LAST = 1000 * MS
STEP = 50 * MS


def rejected(*args):
    try:
        selected(*args)
    except ValueError:
        return
    raise AssertionError('invalid or exhausted sequence accepted')


def audit_one(main, extra, same, late=None):
    # Main and extra denote selected starts. Use a 4 ms exposure and
    # enough logging headroom even for a later selected extra frame.
    issue = max(main, extra) + 15*MS
    def camera(frame, start, name):
        logged = issue+1 if name == late else start+5*MS
        return Camera(frame, start, start+4*MS, logged)
    a = camera(200, main, 'narrow')
    b = camera(200 if same else 400, extra, 'wide')
    p = Prediction(a.frame, b.frame, a.eof, issue, (.1, .2, .3, .4), False)
    return audit([a], [b], [p])


def check():
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    # Rows give first offset, expected ordinal, signed selected skew,
    # and whether the frozen offline skew criterion excludes this pair.
    main_cases = ((24_999_999, 1), (25_000_000, 0), (25_000_001, 0))
    extra_cases = (
        (-25_000_001, 1,  24_999_999, True),
        (-25_000_000, 1,  25_000_000, True),
        (-24_999_999, 0, -24_999_999, True),
        (-10_000_001, 0, -10_000_001, True),
        (-10_000_000, 0, -10_000_000, False),
        ( -9_999_999, 0,  -9_999_999, False),
        (  9_999_999, 0,   9_999_999, False),
        ( 10_000_000, 0,  10_000_000, False),
        ( 10_000_001, 0,  10_000_001, True),
    )
    counts = Counter()
    def verify(block, main, extra, indices, expected, skew):
        i, j = selected(LAST, main, extra)
        assert (i, j) == indices and extra[j]-main[i] == expected
        for same in (False, True):
            result = audit_one(main[i], extra[j], same)
            assert result['paired_unique'] == 1 and result['models'] == 1
            assert result['reasons_nonexclusive'] == ({'skew': 1} if skew else {})
            assert result['accepted'] == int(not skew)
            counts[block, same, 'skew' if skew else 'accepted'] += 1
    for offset, index in main_cases:
        t = LAST + offset
        verify('M', (t, t+STEP), (t+index*STEP,), (index, 0), 0, False)
    t = 1100*MS
    for offset, index, signed, skew in extra_cases:
        verify('E', (t,), (t+offset, t+offset+STEP), (0, index), signed, skew)
    for same in (False, True):
        assert (counts['M', same, 'accepted'], counts['E', same, 'accepted'],
                counts['E', same, 'skew']) == (3, 4, 5)
        for camera in ('narrow', 'wide'):
            assert selected(LAST, (t,), (t,)) == (0, 0)
            r = audit_one(t, t, same, camera)
            assert not r['accepted'] and r['reasons_nonexclusive'] == {'later_'+camera: 1}
    for invalid in ((), (0,), (-1,), (True,), (float(t),), (t, t), (t, t-1)):
        rejected(LAST, invalid, (t,))
        rejected(LAST, (t,), invalid)
    for bad in (0, -1, True, float(LAST)):
        rejected(bad, (t,), (t,))
    rejected(LAST, (t,), (LAST, t))
    rejected(LAST, (t,), (LAST-1, t))
    rejected(LAST, (LAST+24_999_999,), (t,))
    rejected(LAST, (t,), (t-25*MS,))
    assert sum(counts.values()) == 24
    print('PASS synthetic selection and audit', sorted(counts.items()))
    print('Separate probes: four one-nanosecond late camera messages and invalid inputs')


if __name__ == '__main__':
    check()
