"""Check every sign and bracket location while allowing solver rounding across CPUs."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path

import measure
from certificate import proof


def run():
    saved = Path(__file__).with_name('scores.txt').read_text().splitlines()
    proof(saved)
    stream = StringIO()
    with redirect_stdout(stream):
        measure.run()
    live = stream.getvalue().splitlines()
    assert len(live) == len(saved) and live[0] == saved[0]
    for a,b in zip(live[1:34], saved[1:34], strict=True):
        x, y = a.split(), b.split()
        assert x[0] == y[0] and x[4:] == y[4:]
        for j in range(1,4):
            assert abs(F(x[j])-F(y[j])) <= F(1,10**12)
    assert live[34:39] == saved[34:39]
    row = live[-1].split()
    assert row[:2] == ['first','loss'] and row[4:] == ['assignments','15']
    lo, hi = map(F, row[2:4])
    assert F('0.11232474') < lo < hi < F('0.11232475')
    print('PASS 99 moment entries, 33 sign pairs, three fixed weights and first loss')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
