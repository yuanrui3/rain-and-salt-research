"""Replay the frozen fold assignments with a seven-bit material input only."""
from collections import Counter
from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
import sys

import numpy as np
from test_stream import encode, decode

HERE = Path(__file__).resolve().parent
FOLDS = HERE.parent/'fold-choice'
sys.path.insert(0, str(FOLDS))
import score as fits

base = fits.base
study = base.study
S = base.S
CHANNELS = ('rough', 'normal')
TOL = 1e-12


def load(path):
    spec = spec_from_file_location('check_'+path.stem, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def close(x, y, atol=TOL):
    np.testing.assert_allclose(x, y, rtol=0, atol=atol, equal_nan=False)


def archive():
    fields = (FOLDS/'scores.txt').read_text().splitlines()
    assert fields[0] == 'assignment digest channel main both difference direction'
    rows = {}
    for line in fields[1:]:
        k, digest, name, m, b, d, direction = line.split()
        key = int(k), name
        assert key not in rows
        rows[key] = digest, np.array([m, b, d], float), direction
    assert len(rows) == 33*5
    return rows


def limits(audit):
    output = audit.reconstruct(audit.residuals('neural'), 1.)
    errors = output[::2]-output[1::2]
    r = errors[..., 3]
    span = np.maximum(0., r.max(axis=0))-np.minimum(0., r.min(axis=0))
    values = np.array([span.max(), 2*np.linalg.norm(errors[..., :3], axis=2).max()])
    row = (HERE/'signed.txt').read_text().splitlines()[2].split()
    assert row[0] == 'original'
    close(values, np.asarray(row[2:], float))
    return values+TOL


def responses(data):
    return data[:, :, ::2]-data[:, :, 1::2]


def sizes(d):
    return np.stack((abs(d[..., 3]), np.linalg.norm(d[..., :3], axis=-1)), axis=-1)


def reduce(data, alternate):
    if alternate:
        # First take late minus early within each history.
        dv = data[:, :, 2:]-data[:, :, :2]
        d = dv[:, :, 0]-dv[:, :, 1]
        scale = np.sqrt(164*16)
        values = np.array([[np.linalg.norm(z[..., 3].ravel())/scale,
                            np.linalg.norm(z[..., :3].ravel())/scale] for z in d])
    else:
        contrasts = responses(data)
        d = contrasts[:, :, 1]-contrasts[:, :, 0]
        values = np.sqrt(np.mean(sizes(d)**2, axis=(1, 2)))
    assert values.shape == (2, 2)
    return np.column_stack((values.T, values[1]-values[0]))


def evaluate(states, ref, trace, coeff):
    assert states.shape == (2, 164, 4, 2)
    gate = S.smooth((S.packed(ref)[..., 0]/255.-.04)/.90)
    alt_mask = trace.codes(ref)[0].reshape(164, 2)
    close(gate, alt_mask)
    assert (gate == 0).any() and (gate > 0).any()
    mask = np.tile(gate, (2, 1, 2))
    weight = np.broadcast_to(alt_mask[:, [0, 1, 0, 1]], mask.shape)
    source = S.packed(states)[..., 2].astype(int)
    raw = trace.codes(states)[1].reshape(source.shape).astype(int)
    np.testing.assert_array_equal(source, raw)
    stream = encode(raw.ravel().tolist())
    assert 8*len(stream) == 7*source.size
    decoded = np.array(decode(stream, raw.size)).reshape(raw.shape)
    fields, scores = [], []
    for indices, reconstructed in ((source, raw), (source & ~1, decoded)):
        np.testing.assert_array_equal(indices, reconstructed)
        data = S.material(indices/255., mask, 'neural')
        assert data.shape == (2, 164, 4, 16, 4)
        # Fixed full-coverage corrections, with independent gates before normalization.
        correction = coeff[reconstructed]
        g = (reconstructed/255.*weight)[..., None]
        slope = .14*g[..., None]*correction[..., :2]
        z = 1/np.hypot(1., np.hypot(slope[..., 0], slope[..., 1]))
        check = np.stack((slope[..., 0]*z, slope[..., 1]*z, z,
                          .09+g*(.42+.16*correction[..., 2])), axis=-1)
        close(data, check)
        a, b = reduce(data, False), reduce(check, True)
        close(a, b)
        assert list(map(base.sign, a[:, 2])) == list(map(base.sign, b[:, 2]))
        fields.append(data)
        scores.append(a)
    unchanged = (source == decoded) | (mask == 0)
    np.testing.assert_array_equal(fields[0][unchanged], fields[1][unchanged])
    peak = sizes(responses(fields[1])-responses(fields[0])).max(axis=(0, 1, 2, 3))
    return *scores, peak


def run():
    assert tuple(base.ARMS) == ('main', 'both')
    trace = load(base.P/'trace.py')
    audit = load(HERE/'audit.py')
    source = trace.fixture()
    log = trace.record()
    trace.check(log, source)
    with redirect_stdout(StringIO()):
        x, folds, ref, _, _ = study.inputs()
    np.testing.assert_array_equal(x, log[1][0])
    np.testing.assert_array_equal(ref, log[2][0][2])
    rows = archive()
    coeff = audit.residuals('neural')
    bounds = limits(audit)
    transitions = [Counter(), Counter()]
    changes, certificates = Counter(), Counter()
    print('channel_bounds', *(format(v, '.13e') for v in bounds))
    print('assignment digest channel main8 both8 gap8 sign8 main7 both7 gap7 sign7 peak certified')
    for k, labels, digest in fits.assignments():
        if k == 0:
            np.testing.assert_array_equal(labels, folds)
        states = fits.fit(x, ref, labels)
        if k in (0, 1, 32):
            with redirect_stdout(StringIO()):
                replay = study.crossfit(x, labels, ref)
            for arm, state in zip(base.ARMS, states, strict=True):
                close(state, replay[arm], 1e-9)
                np.testing.assert_array_equal(S.packed(state), S.packed(replay[arm]))
        old, new, peak = evaluate(states, ref, trace, coeff)
        assert (peak <= bounds+TOL).all()
        assert (abs(new[:, :2]-old[:, :2]) <= 2*bounds[:, None]+TOL).all()
        assert (abs(new[:, 2]-old[:, 2]) <= 4*bounds+TOL).all()
        changed = 0
        strict = True
        for j, name in enumerate(CHANNELS):
            expected, baseline, sign = rows[k, 'byte_'+name]
            assert digest == expected
            close(old[j], baseline)
            a, b = base.sign(old[j, 2]), base.sign(new[j, 2])
            assert sign == a
            proof = abs(old[j, 2]) > 4*bounds[j]+1e-9
            assert not proof or a == b != 'T'
            certificates[name] += int(proof)
            changed += int(a != b)
            strict &= a == b != 'T'
            if k:
                transitions[j][a+b] += 1
            print(k, digest, name, *(format(v, '.13e') for v in old[j]), a,
                  *(format(v, '.13e') for v in new[j]), b, format(peak[j], '.13e'), int(proof))
        if k:
            changes[changed] += 1
        else:
            primary = strict
    print('primary_preserved', primary)
    for name, counts in zip(CHANNELS, transitions):
        assert sum(counts.values()) == 32
        print(name, 'alternatives', *(a+b+'='+str(counts[a+b]) for a in 'LTH' for b in 'LTH'))
        print(name, 'certified_of_33', certificates[name])
    print('alternatives_neither_one_both', *(changes[k] for k in range(3)))


if __name__ == '__main__':
    run()
