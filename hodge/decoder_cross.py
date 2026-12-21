"""Hold the compressed field or the decoding map fixed, in both directions."""
from itertools import product
from math import pi
import numpy as np
from normal_pair import CODECS, fields, encode, decode, read_field, metrics
from pair_decisions import HERE, EPS, parse

MODES = ('Linear', 'Arc')
COLUMNS = ('time material spatial grid input_gap bytes matched_gap '
           'L_area L_gap A_area A_gap max_angle LL_E LL_D LA_E LA_D AL_E AL_D AA_E AA_D')
CONTRASTS = [('AA','LL'), ('LA','LL'), ('AA','AL'), ('AL','LL'), ('AA','LA')]


def split(raw, name):
    if len(raw) != 476 or name not in CODECS:
        raise ValueError('invalid pair layout')
    offsets = (0, 114 if name == 'Split' else 108, 214, 225)
    scales = {start+offset+i for start in (0,238) for offset in offsets for i in range(4)}
    return tuple(bytes(x for j, x in enumerate(raw) if (j in scales) == yes)
                 for yes in (True, False))


def kind(a, b, name):
    h, c = split(a, name)
    g, d = split(b, name)
    return ('same','codes','scales','both')[2*(h != g)+(c != d)]


def maximum(a, b):
    if a is None or b is None:
        return None
    return np.max(np.abs(a-b))


def gap(u, v):
    det = u[:,0]*v[:,1] - u[:,1]*v[:,0]
    radii = np.linalg.norm(u, axis=1) + np.linalg.norm(v, axis=1)
    if not np.all(radii < pi):
        raise ValueError('outside proof domain')
    return np.max(np.abs(det)), np.max(radii)


def score(source, code, incoming):
    raw = [encode(source, name, code, incoming) for name in MODES]
    delta = maximum(*(fields(source, name) for name in MODES))
    distances, restored, loss, angles = [], [], [], []
    for data in raw:
        area, bound = gap(*(read_field(block, code, incoming)
                            for block in (data[:238], data[238:])))
        angles.append(bound)
        for name in MODES:
            try:
                image = decode(data, name, code, incoming)
            except ValueError:
                image = None
            if image is None or np.any(image[..., 2] <= 0):
                image = None
                loss.extend((None, None))
            else:
                loss.extend(metrics(source, image)[:2])
            restored.append(image)
        distances.extend([area, maximum(*restored[-2:])])
    numbers = [maximum(restored[0], restored[-1]), *distances, max(angles), *loss]
    return [delta, kind(*raw, code), *numbers]


def emit(records, reference):
    def fmt(x):
        if x is None:
            return 'X'
        return x if isinstance(x, str) else format(x, '.17g')

    yield COLUMNS
    for t, mat, source in records:
        for code, grid in product(CODECS, ('out', 'in')):
            key = (t, mat, code, grid)
            values = score(source, code, grid == 'in')
            for name, i in zip(MODES, (8,14)):
                old = reference[(*key,name)]
                if old is None:
                    assert values[i:i+2] == [None, None]
                else:
                    np.testing.assert_allclose(values[i:i+2], old[:2], rtol=0, atol=2e-14)
            yield ' '.join(map(str,key))+' '+' '.join(map(fmt,values))


def parse_cross(lines):
    it = iter(lines)
    if next(it) != COLUMNS:
        raise ValueError('bad header')
    for line in it:
        entries = line.split()
        row = dict(zip(COLUMNS.split(), entries, strict=True))
        for k in COLUMNS.split()[4:]:
            if k == 'bytes':
                continue
            if row[k] == 'X':
                row[k] = None
                continue
            value = float(row[k])
            if not np.isfinite(value) or value < 0:
                raise ValueError('bad measurement')
            row[k] = value
        yield row


def tag(row, first, second):
    text = ''
    for suffix in ('_E','_D'):
        a, b = row[first+suffix], row[second+suffix]
        if a is None or b is None:
            return 'XX'
        text += 'T' if abs(a-b) <= EPS else 'W' if a < b else 'L'
    return text


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from trace import inputs
    reference = parse((HERE/'pair_scores.txt').read_text().splitlines())
    for line in emit(inputs(), reference):
        print(line)
