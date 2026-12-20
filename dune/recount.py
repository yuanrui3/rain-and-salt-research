"""Validate derived support totals and check the nested maxima in the two primary cases."""
from pathlib import Path
from check_support import verify

ROOT = Path(__file__).resolve().parent


def main():
    original = (ROOT/'bounds.txt').read_text(encoding='ascii')
    derived = (ROOT/'deletions.txt').read_text(encoding='ascii')
    counts = verify(original, derived)
    rows = [line.split() for line in derived.splitlines()[1:]]
    primary = [r[0] for r in rows if r[2:4] == ['64','1/100'] and int(r[5]) > 0]
    assert primary == ['T04','T07']
    for name in primary:
        cases = [r for r in rows if r[0] == name]
        assert len(cases) == 9 and all(r[5:7] == ['1','1'] for r in cases)
        peaks = {int(r[2]):int(r[6]) for r in map(str.split,original.splitlines())
                 if r[:2] == ['score',name]}
        assert peaks[128]//2 == peaks[64] and peaks[64]//2 == peaks[32]
    print(counts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
