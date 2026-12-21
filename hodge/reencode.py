"""Check whole recorded byte streams against candidate inputs, on one CPU."""
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
import edge_code as ec
from trace import inputs, assign, slopes, contact
from swap import eligible, PAIRS, PRIMARY, TOL
from check_writer import blocks, write
from test_edge_code import read
from test_trace import fields

CODES = ('Direct','Cosine','Split')


@lru_cache(maxsize=512)
def streams(buf):
    # Reuse only byte-identical uncompressed fields, separately for each run.
    vector = np.frombuffer(buf,dtype=np.float64)
    assert vector.shape==(412,) and np.isfinite(vector).all()
    baseline = blocks(vector)
    result = {}
    for label in CODES:
        data = ec.encode(label,vector)
        expected = b''.join(write(a,4) for a in baseline[label])
        if len(data)!=214 or data!=expected:
            raise ArithmeticError('independent writer disagreement for '+label)
        np.testing.assert_allclose(ec.basis(label) @ read(data,label),
                                   ec.decode(label,data),rtol=0,atol=1e-15)
        result[label] = data
    return result


@dataclass
class Study:
    changed: np.ndarray
    matches: dict
    reversals: dict


def placement(normal,incoming,pairs):
    # Index 0 is the intact observation. Move the two branches together.
    order = np.tile(np.arange(221),(len(pairs)+1,1))
    for k,(i,j) in enumerate(pairs,1):
        order[k,i],order[k,j] = j,i
    off,on = normal
    delta = slopes(on)-slopes(off)
    targets = []
    for ix in order:
        y = assign(slopes(on[ix])-slopes(off[ix]),incoming)
        assert y.tobytes()==assign(delta[ix],incoming).tobytes()
        targets.append(y)
    targets = np.array(targets)
    assert targets.dtype==np.float64
    # Independent coordinate loops and scalar division for the initial slopes.
    original,_ = fields(normal,incoming)
    np.testing.assert_array_equal(original,targets[0])
    assert np.array_equal(np.any(targets[1:]!=targets[0],axis=1),
                          np.array([t.tobytes()!=targets[0].tobytes() for t in targets[1:]]))
    return targets


def summarize(targets):
    intact = streams(targets[0].tobytes())
    for code in CODES:
        assert ec.encode(code,targets[0])==intact[code]
    old = {c:ec.decode(c,intact[c]) for c in CODES}
    loss = {c:np.mean((p-targets)**2,axis=1) for c,p in old.items()}
    change = np.any(targets[1:]!=targets[0],axis=1)
    moved = [streams(t.tobytes()) for t in targets[1:]]
    equal = {c:np.array([m[c]==intact[c] for m in moved]) for c in CODES}
    assert all(match[~change].all() for match in equal.values())
    flips = {}
    for a,b in PAIRS:
        gap = loss[a]-loss[b]
        flips[a,b] = ((gap[0] > TOL) & (gap[1:] < -TOL)) | ((gap[0] < -TOL) & (gap[1:] > TOL))
        assert not np.any(flips[a,b] & ~change)
    return Study(change,equal,flips)


def run():
    history = np.stack([contact.matched(t)[0] for t in contact.TIMES])
    pairs,_ = eligible(history)
    assert len(pairs)==145
    studies = {}
    for time,mat,normal in inputs():
        for incoming in (False,True):
            key = time,mat,'in' if incoming else 'out'
            studies[key] = summarize(placement(normal,incoming,pairs))
    return pairs,studies


def matches_all(study):
    return np.logical_and.reduce(list(study.matches.values()))


def report(pairs,studies):
    print('pairs',len(pairs),'record_bytes',214)
    print('field seconds material direction unchanged changed Direct Cosine Split all')
    for key,s in studies.items():
        print('field',*key,(~s.changed).sum(),s.changed.sum(),
              *((s.changed & s.matches[c]).sum() for c in CODES),
              (s.changed & matches_all(s)).sum())
    print('pair seconds material direction first second raw_flips both_changed both_flips third third_changed third_flips')
    for key,s in studies.items():
        for a,b in PAIRS:
            c, = set(CODES)-{a,b}
            flip = s.reversals[a,b]
            joint = s.changed & s.matches[a] & s.matches[b]
            control = s.changed & s.matches[c]
            print('pair',*key,a,b,flip.sum(),joint.sum(),(flip&joint).sum(),
                  c,control.sum(),(flip&control).sum())
    primary = studies[PRIMARY]
    loses = primary.reversals[PAIRS[0]] | primary.reversals[PAIRS[1]]
    panel = [s for key,s in studies.items() if key[1:]==PRIMARY[1:]]
    assert len(panel)==9
    print('scope visits same_input changed_input retained_identical retained_changed raw_losses retained_losses')
    for series in ([primary],panel):
        keep = np.logical_and.reduce([matches_all(s) for s in series])
        moved = np.logical_or.reduce([s.changed for s in series])
        print('scope',len(series),(~moved).sum(),moved.sum(),(keep&~moved).sum(),
              (keep&moved).sum(),loses.sum(),(keep&loses).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*run())
