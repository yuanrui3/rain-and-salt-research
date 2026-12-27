"""Match timing and frost precision on one ordered capture."""
from contextlib import redirect_stdout
from decimal import localcontext
from io import StringIO
from itertools import product
from pathlib import Path
from unittest.mock import patch
import numpy as np
import encoding_membership as enc
import solver_timing as s

PAIRS = tuple(product(enc.ENC,repeat=2))


def compare(fields,ref,t):
    def ice(x):
        return np.maximum(-x[...,0,None,None],0)
    values,oracle = [],[]
    with localcontext() as ctx:
        ctx.prec = 60
        for name in enc.MODELS:
            q,f = fields[name]
            values.append(np.stack([s.scores(ice(q),ice(ref)),
                s.scores(f[...,3:],t[...,3:]),s.scores(f[...,:3],t[...,:3])],axis=1))
            oracle.append(np.stack([s.decimal_scores(*row) for row in zip(q,f,ref,t,strict=True)]))
        d = s.direction(values[1],values[0])
        delta = oracle[1]-oracle[0]
        assert np.array_equal(d,(delta>s.dec.TOL).astype(int)-(delta < -s.dec.TOL).astype(int))
    return d


def intersection(blocks):
    if not blocks or any(x.shape!=blocks[0].shape or x.dtype!=bool for x in blocks):
        raise ValueError('need aligned flags')
    return np.stack(blocks).all(axis=0)


def replay():
    data = {}
    keys = []
    def record(labels,fields,ref,t,pred,truth,config):
        if not keys:
            keys.extend(labels)
        assert tuple(keys)==tuple(labels) and len(keys)==164
        d = compare(fields,ref,t)
        for row,label in zip(d,labels.values(),strict=True):
            actual = [row[0,0],row[0,3],row[1,0],row[2,0],row[1,3],row[2,3]]
            assert ''.join('LTH'[v+1] for v in actual)==label
        assert (pred,truth,config) not in data
        data[pred,truth,config] = d
    capture = enc.M.measure()
    with patch.object(enc.M,'measure',return_value=capture):
        prior = enc.evaluate(record)
        robust = np.array([row[0] for row in s.ident.decisions()])
    stdout = StringIO()
    with redirect_stdout(stdout):
        enc.report(prior)
    assert stdout.getvalue()==Path(enc.__file__).with_name('encoding_membership.txt').read_text()
    assert len(data)==16 and robust.sum()==1
    base = data['byte','byte',s.ident.CONFIGS[0]]
    for (p,t,c),d in data.items():
        assert np.array_equal(d[:,0],base[:,0])
        assert np.array_equal(d[:,:,0],data[p,'byte',c][:,:,0])
    return data,robust


def report():
    data,keep = replay()
    rows = {}
    for p,t in PAIRS:
        blocks = []
        for c in s.ident.CONFIGS:
            d = data[p,t,c]
            print(p,t,*c,*s.labels(d[keep][0]))
            blocks.append(s.flags(d)[:,2:])
        joined = intersection(blocks)
        if p==t=='byte':
            assert np.array_equal(joined[:,1],keep)
        rows[p,t] = joined
        print('counts',p,t,*joined.sum(axis=0),*joined[keep].sum(axis=0))
    for name,parts in [('matched',[rows[p,t] for p,t in PAIRS if p==t]),
                       ('all',list(rows.values()))]:
        joined = intersection(parts)
        print(name,*joined.sum(axis=0),*joined[keep].sum(axis=0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
