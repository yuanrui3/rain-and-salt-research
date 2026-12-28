"""Cross-multiply each rational boundary and compare the entire finite code path."""
from pathlib import Path
import numpy as np
from patch_fill import crossings, family, fixture, load_model
from patch_normal import forecast
from patch_sweep import sweep, endpoints


def check(left, right):
    x, codes = sweep(left, right)
    assert len(x)+1 == len(codes)
    assert all(a < b for a, b in zip(x, x[1:]))
    jumps = np.diff(codes.astype(int), axis=0)
    assert ((jumps == 0) | (jumps == 1)).all() and jumps.any(axis=1).all()
    for j, (lo, hi) in enumerate(zip(left, right, strict=True)):
        a, b = float(lo).as_integer_ratio()
        c, d = float(hi).as_integer_ratio()
        assert codes[0, j] == (2*a+b)//(2*b)
        assert codes[-1, j] == (2*c+d)//(2*d)
        for k in np.flatnonzero(jumps[:, j]):
            p, q = x[k].numerator, x[k].denominator
            assert 0 < p <= q
            assert 2*(a*d*(q-p)+c*b*p) == (2*int(codes[k, j])+1)*b*d*q
    return codes


def main():
    # Initial tie, simultaneous interior changes, flat half-integer and final tie.
    toy = check([.5, 0., 1., 2.5, 0.], [.5, 1., 2., 2.5, .5])
    assert toy.tolist() == [[1, 0, 1, 3, 0], [1, 1, 2, 3, 0], [1, 1, 2, 3, 1]]
    assert check([.5], [.5]).tolist() == [[1]]
    here = Path(__file__).resolve().parent
    rows = np.loadtxt(here/'patch-sweep.txt', skiprows=1, dtype=int)
    filled = np.loadtxt(here/'patch-fill.txt', skiprows=1, dtype=int)
    assert rows.shape == (26, 7)
    starts, _, events = fixture(load_model())
    for i, (z, event) in enumerate(zip(starts, events['cold'], strict=True)):
        a, b, _ = endpoints(z, event)
        codes = check(a, b)
        grid = crossings(z, event, family(z))
        sampled, _ = forecast(z, event, grid)
        mask = np.r_[True, np.any(sampled[1:] != sampled[:-1], axis=1)]
        np.testing.assert_array_equal(codes, sampled[mask])
        assert rows[i, :4].tolist() == [i, len(codes)-1, 0, 0]
        assert (codes[-1]-codes[0]).sum() == len(codes)-1
        assert (np.modf(b)[0] != .5).all()
        np.testing.assert_array_equal(rows[i, 4:], filled[i, 4::2])
    assert rows[:, 1].sum() == 48581


if __name__ == '__main__':
    main()
