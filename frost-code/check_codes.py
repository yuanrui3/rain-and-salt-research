"""Audit the archived code lists and witnesses using the independent material."""
from pathlib import Path
import numpy as np
from audit import residuals, reconstruct
from test_storage import verify


def read_choice(fields, name, representatives, data):
    assert fields[0] == name and len(fields) == 11
    assert int(fields[1]) == len(set(representatives))
    errors = data-data[representatives]
    chord = np.sqrt((errors[..., :3]**2).sum(axis=2))
    rough = abs(errors[..., 3])
    for start, values in ((2, chord), (6, rough)):
        value = float(fields[start])
        i, r, j = map(int, fields[start+1:start+4])
        assert 0 <= i < 218 and r == representatives[i] and 0 <= j < 16
        assert abs(values[i, j]-value) < 1e-12
        assert abs(values.max()-value) < 1e-12
    peak = max(chord.max(), rough.max())
    assert fields[-1] == ''.join('Y' if peak <= t else 'N' for t in (1/510, 1/255, 2/255))
    return peak


def uniform(count):
    # Assign each integer to the first bin whose upper edge exceeds it.
    ids = [((i+1)*count-1)//218 for i in range(218)]
    groups = [[i for i in range(218) if ids[i] == j] for j in range(count)]
    return [groups[j][(len(groups[j])-1)//2] for j in ids]


def check(text):
    lines = iter(text.splitlines())
    for mode in ('neural', 'reference'):
        data = reconstruct(residuals(mode), 1.)
        assert next(lines).split()[0] == mode
        for bits in range(5, 9):
            read_choice(next(lines).split(), 'uniform'+str(bits), uniform(min(218, 2**bits)), data)
        for index, budget in enumerate((1/510, 1/255, 2/255)):
            result = next(lines).split()
            equal = next(lines).split()
            storage = next(lines).split()
            header, *parts = next(lines).split()
            assert header == 'code'
            bins = [tuple(map(int, pair.split('/'))) for pair in parts]
            verify(bins)
            k = len(bins)
            reps = [next(r for end, r in bins if end >= i) for i in range(218)]
            assert read_choice(result, 'minimum'+str(index), reps, data) <= budget
            read_choice(equal, 'equal'+str(index), uniform(k), data)
            width = next(w for w in range(9) if 2**w >= k)
            saving = next((n for n in range(1, 4097) if 1+2*k+(n*width+7)//8 < n), None)
            assert storage == ['width', str(width), 'header', str(1+2*k), 'first_saving', str(saving)]
            if index == 0:
                assert next(lines) == 'six_bits_sufficient '+str(k <= 64)
    assert next(lines).startswith('PASS ') and next(lines, None) is None


if __name__ == '__main__':
    check(Path(__file__).with_name('results.txt').read_text())
    print('PASS archived code streams, both metric maxima, witness sites, controls and storage')
