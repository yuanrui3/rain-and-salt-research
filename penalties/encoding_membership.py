"""Vary prediction and target frost precision on the same registered sites."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from unittest.mock import patch
import numpy as np
import accuracy_transfer as prior
import joint_accuracy as joint
import membership

ENC = ('byte','continuous')
MODELS = ('main','both')
M = prior.measure


def frost(q,encoding):
    x = np.clip(-q[...,0]/1.6,0.,1.)
    raw = .85*q[...,1]*x*x*(3-2*x)
    packed = M.S.packed(q)[...,2]/255.
    np.testing.assert_array_equal(packed,np.floor(raw*255+.5)/255.)
    assert encoding in ENC
    return raw if encoding=='continuous' else packed


def inputs():
    capture = []
    original = M.measure
    def watch():
        capture.append(original())
        return capture[-1]
    with patch.object(M,'measure',watch),redirect_stdout(StringIO()):
        groups,counts = membership.replay()
    assert counts==(159, *([0]*14),5)
    (data,) = capture
    return groups,data


def evaluate(oracle=None):
    baseline,(ref,rc,truth,cases) = inputs()
    keys = tuple(next(iter(baseline.values())))
    targets = {enc:M.render(frost(ref,enc),rc,'analytic')[0] for enc in ENC}
    np.testing.assert_array_equal(targets['byte'],truth)
    archived = Path(__file__).with_name('joint_accuracy.txt').read_text().splitlines()
    result = {}
    for pred in ENC:
        for cond in membership.CONDITIONS:
            mode,source = cond
            fields = {}
            for arm in MODELS:
                q,pc,_,old = cases[arm]
                code = rc if source=='reference' else pc
                field,g = M.render(frost(q,pred),code,mode)
                np.testing.assert_array_equal(g,old[cond][1])
                if pred=='byte':
                    np.testing.assert_array_equal(field,old[cond][0])
                fields[arm] = q,field
            for enc,t in targets.items():
                values = []
                for q,f in fields.values():
                    core = joint.channel_scores(q,ref[:,:2],f)
                    errors = [prior.paired_error(f[...,col],t[...,col])[0]
                              for col in (slice(3,4),slice(0,3))]
                    values.append(np.column_stack((core,*errors)))
                delta = values[1]-values[0]
                assert delta.shape==(164,6) and np.isfinite(delta).all()
                labels = {key:''.join('LTH'[j+1] for j in row)
                          for key,row in zip(keys,prior.sign(delta),strict=True)}
                if pred==enc=='byte':
                    assert labels==baseline[cond]
                if enc=='continuous':
                    assert all(v[:4]==result[pred,'byte',cond][k][:4] for k,v in labels.items())
                if cond==('neural','reference'):
                    totals = Counter(v[:4] for v in labels.values())
                    assert sum(totals.values())==164
                    for row in archived[1:82]:
                        parts = row.split()
                        assert totals[''.join(parts[:4])]==int(parts[4+ENC.index(pred)])
                if oracle:
                    oracle(labels,fields,ref,t,pred,enc,cond)
                result[pred,enc,cond] = labels
    return result


def summary(result):
    original = None
    for pred,enc in product(ENC,repeat=2):
        sets = [{k for k,v in result[pred,enc,c].items() if v=='LLHHHH'}
                for c in membership.CONDITIONS]
        if original is None:
            original = sets[0]
            assert len(original)==5 and all(s==original for s in sets)
        stats = [(len(s),len(s&original),len(s-original)) for s in
                 (*sets,set.intersection(*sets),set.union(*sets))]
        yield pred,enc,stats


def report(result):
    for pred,enc,stats in summary(result):
        print(pred,enc,*('/'.join(map(str,v)) for v in stats))

    for (pred,enc,(mode,coverage)),labels in sorted(result.items()):
        counts = Counter(labels.values())
        assert sum(counts.values())==164
        for code,n in sorted(counts.items()):
            print(pred,enc,mode,coverage,code,n)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report(evaluate())
