"""Check the public sampling table using only reported constraints."""
from pathlib import Path
from sampling import estimates
from sampling_summary import FIRST, LAST, COUNT, CLEAR, STOP, STEPS, forced, phase, summary


def check():
    root = Path(__file__).resolve().parent
    pilot = (root/'PilotResults.md').read_text()
    report = (root/'SamplingResults.md').read_text()
    assert f'tick {FIRST} and the last at {LAST}' in pilot
    assert f'{COUNT} loaded intervals' in pilot and f'{CLEAR}, pre-step' in pilot
    assert '556 and 565 and then sampled no further load' in report
    assert '574, **933 ms early**' in report and CLEAR-574 == 933
    assert 'For **both clearance rules**' in report and 'one exact estimate' in report
    holes = forced(FIRST, LAST, COUNT, 574, 9)
    assert len(holes) == 103 and min(holes) == 574 and max(holes) == 1492

    def fixture(gaps, hit, initial):
        return [(t, hit and FIRST <= t <= LAST and t not in gaps,
                 not hit or (initial and t < FIRST) or t >= CLEAR) for t in range(STOP)]

    streams = [fixture(holes, True, initial) for initial in (False, True)]
    miss = fixture(set(), False, True)
    for k in STEPS:
        row = summary(k, holes)
        assert '| '+' | '.join(map(str, row))+' |' in report
        assert sum(row[2:6]) == k
        for p in range(k):
            assert estimates(miss[p::k]) == (None, None, None, False)
            for stream in streams:
                assert estimates(stream[p::k]) == phase(k, p, holes)
    assert phase(9, 574%9, holes) == (574, 1510, 1510, False)
    for count in (COUNT-1, COUNT+1):
        try:
            forced(FIRST, LAST, count, 574, 9)
        except ValueError:
            continue
        raise AssertionError(count)
    # Moving one isolated hole changes the nine-tick phase but preserves the totals.
    alternative = fixture(holes.symmetric_difference({574,575}), True, False)
    for stream in (streams[0], alternative):
        seen = [t for t, loaded, _ in stream if loaded]
        assert (seen[0], seen[-1], len(seen)) == (FIRST, LAST, COUNT)
        assert sum(y-x > 1 for x, y in zip(seen, seen[1:])) == 103
        assert estimates(stream)[2] == CLEAR
    assert estimates(alternative[574%9::9])[0] != 574
    from window_replay import replay
    for stream in streams:
        flags = ''.join('L' if load else 'C' if clear else 'U' for _, load, clear in stream)
        assert replay(flags, 1500) == (144, (FIRST, LAST, COUNT, 103, CLEAR))
    print('PASS', sum(STEPS), 'phases, two initial conditions, misses and changed gap')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
