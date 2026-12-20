"""Swap only the coverage source on the original storm predictions."""
from pathlib import Path
import sys
import numpy as np

from mask_scores import attribution, counts, mask, scores, validate, verdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'penalties'))
import trace as replay

ARMS = ('main','both','coarse')
MODES = ('neural','analytic')
SOURCES = ('reference','predicted')
FIELDS = {'rough':slice(3,4),'normal':slice(0,3)}
S = replay.SURFACE


def get_inputs():
    captured = replay.record()
    replay.check(captured,replay.fixture())
    ref = captured[2][0][2]
    predictions = {}
    for arm,q,shared,_ in captured[2]:
        if arm in ARMS:
            assert np.array_equal(shared,ref)
            assert q.shape==(164,4,2)
            predictions[arm] = q
    assert set(predictions)==set(ARMS) and ref.shape==(164,2,2)
    return np.tile(ref,(1,2,1)),predictions


def render(frost,code,mode):
    g = mask(code)
    output = S.material(frost,g,'reference' if mode=='analytic' else 'neural')
    assert output.shape==(164,4,16,4)
    assert np.all(output[g*frost==0]==[0,0,1,.09])
    return output,g


def measure():
    ref,states = get_inputs()
    copies = {a:q.copy() for a,q in states.items()}
    base = S.packed(ref)
    rc = base[...,0]
    target,_ = render(base[...,2]/255.,rc,'analytic')
    cases = {}
    for arm in ARMS:
        q = states[arm]
        packed = S.packed(q)
        pc = packed[...,0]
        f = packed[...,2]/255.
        rows = {}
        for mode in MODES:
            for source in SOURCES:
                fields,g = render(f,rc if source=='reference' else pc,mode)
                validate(g,pc if source=='predicted' else rc)
                rows[mode,source] = (fields,g)
        cases[arm] = q,pc,f,rows
    assert all(np.array_equal(states[a],copies[a]) for a in states)
    return ref,rc,target,cases


def report(inputs):
    ref,rc,target,cases = inputs
    result = {}
    for arm in ARMS:
        q,pc,f,rows = cases[arm]
        result['counts',arm] = counts(pc,rc)
        for mode in MODES:
            for name,col in FIELDS.items():
                drift = []
                for source in SOURCES:
                    x = rows[mode,source][0]
                    stats,d = scores(x[...,col],target[...,col])
                    drift.append(d)
                    result['score',arm,mode,name,source] = stats
                result['terms',arm,mode,name] = attribution(*drift)
    for mode in MODES:
        for name in FIELDS:
            for source in SOURCES:
                def value(arm):
                    return result['score',arm,mode,name,source][0]
                delta = value('both')-value('main')
                result['change',mode,name,source,verdict(delta)] = (delta,)
            terms = [np.array(result['terms',a,mode,name]) for a in ARMS[:2]]
            result['difference',mode,name] = tuple(terms[1]-terms[0])
    return result


def emit(rows):
    for key,values in rows.items():
        print(*key,*(values if key[0]=='counts' else [f'{v:.13e}' for v in values]))


if __name__=='__main__':
    from independent import verify
    replayed = measure()
    initial = {a:replayed[3][a][0].copy() for a in ARMS}
    rows = report(replayed)
    verify(replayed,rows)
    assert all(np.array_equal(initial[a],replayed[3][a][0]) for a in ARMS)
    emit(rows)
