"""Indirect lookup by full forcing and initial state, scalar residual route."""
import reference_membership as r
from test_membership import scores
from pathlib import Path
import numpy as np
import independent


def compare_targets(original,finer,enc):
    outputs = []
    codes = []
    for ref in (original,finer):
        cov,frost,gate = independent.inputs(ref)
        codes.append((cov,frost,gate))
        if enc=='byte':
            raw = frost/255
        else:
            t = np.clip(-ref[...,0]/1.6,0.,1.)
            raw = .85*ref[...,1]*(3*t**2-2*t**3)
        outputs.append(independent.shader(raw,gate,'analytic'))
    assert [np.count_nonzero(x[:,:2]!=y[:,:2]) for x,y in zip(*codes,strict=True)]==[0,1,0]
    changes = np.max(np.abs(outputs[0]-outputs[1]),axis=(2,3))>1e-12
    assert np.array_equal(changes[:,:2],changes[:,2:])
    assert changes[:,:2].sum()==(1 if enc=='byte' else 184)
    return outputs


def verify():
    z,w = r.M.replay.fixture()
    index = {(a.tobytes(),b.tobytes()):i for i,(a,b) in enumerate(
             zip(z.reshape(164,2,-1),w.reshape(164,2,-1),strict=True))}
    assert len(index)==164
    seen = set()
    article = Path(__file__).with_name('ReferenceMembership.md').read_text()
    def check(enc,cond,labels,new,fields,state,target,baseline,truth):
        assert (enc,cond) not in seen
        seen.add((enc,cond))
        first,last = compare_targets(baseline,state,enc)
        np.testing.assert_allclose(first,truth,atol=1e-12,rtol=0)
        np.testing.assert_allclose(last,target,atol=1e-12,rtol=0)
        moved = [0]*6
        for key in reversed(new):
            i = index[key[1:]]
            assert i==key[0]
            raw = []
            for arm in ('main','both'):
                q,f = fields[arm]
                raw.append(scores(q[i],state[i],f[i],target[i]))
            delta = [b-a for a,b in zip(*raw,strict=True)]
            code = ''.join('L' if d< -1e-9 else 'H' if d>1e-9 else 'T' for d in delta)
            assert code==new[key]
            assert (code=='LLHHHH')==(labels[key]=='LLHHHH')
            for j,(x,y) in enumerate(zip(code,labels[key],strict=True)):
                moved[j]+=int(x!=y)
        expected = [1,1] if enc=='byte' else ([1,0] if cond[0]=='neural' else [0,1])
        assert moved==[0]*4+expected
        assert f'| {enc.title()} | {cond[0].title()} | {moved[4]} | {moved[5]} |' in article
    r.replay(check)
    assert len(seen)==8


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
