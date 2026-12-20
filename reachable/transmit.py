"""Registered material response to the constructed one-code crossing."""
from fractions import Fraction as F
import numpy as np

from nearby import C,B,LEFT,analytic,certificate,cell,code,packed
from test_identity import advance_heat,geometric,smooth
from surface import checked

DEPTHS = ('0','4','12','20','control')
GATES = ('10s','2s','open','closed')
MODES = ('reference','neural')
EPS = 1e-12
HEADER = ('depth gate left_mask right_mask model rough_raw rough_byte rough_diff '
          'normal_raw normal_byte normal_diff both')


def masks(pair,seconds):
    assert seconds in (2,10)
    dt,n = F(seconds,3600),1920//seconds
    event = np.array([[0,.5,1920,-3,1,0,0,0,0,80,0]]*2,float)
    z = cell.advance(np.column_stack((np.asarray(pair,float),[0.,0.])),event,seconds)
    answers = []
    for h in pair:
        heat = geometric(h,-C,B,dt,n)
        assert heat==advance_heat(h,-C,B,dt,n)
        coverage = code(smooth(-heat*F(4,5)))
        weight = smooth((F(coverage,255)-F(1,25))/F(9,10))
        answers.append((float(heat),coverage,float(weight)))
    np.testing.assert_allclose(z[:,0],[a[0] for a in answers],rtol=0,atol=EPS)
    byte = packed(z)[:,0]
    np.testing.assert_array_equal(byte,[a[1] for a in answers])
    gate = cell.smooth((byte/255.-.04)/.90)
    np.testing.assert_allclose(gate,[a[2] for a in answers],rtol=0,atol=EPS)
    return gate


def contrasts(fields):
    if fields.shape!=(2,2,16,4) or not np.isfinite(fields).all():
        raise ValueError('expected finite paired material arrays')
    a = fields[:,0]-fields[:,1]
    b = fields[0]-fields[1]
    drift = a[0]-a[1]
    np.testing.assert_allclose(drift,b[0]-b[1],atol=EPS,rtol=0)
    return np.sqrt(np.mean(drift[:,3]**2)),np.sqrt(np.mean(np.sum(drift[:,:3]**2,axis=1)))


def decision(raw,coded):
    if len(raw)!=2 or len(coded)!=2:
        raise ValueError('both channels required')
    return all(b>EPS and b-a>EPS for a,b in zip(raw,coded,strict=True))


def check_jump(codes,gate,model,measured):
    # All left terms cancel. Only the right site's change from 0 to 1
    # remains. At 1/255 roughness is inside the final clamp.
    if not np.array_equal(codes,[[1,0],[1,1]]):
        raise ValueError('expected one code on the right branch')
    from surface import SITES,vector
    g = float(gate[1])
    def change(u,v):
        return np.subtract(vector(u,v,1/255,g,model),vector(u,v,0.,g,model))
    delta = np.array([change(u,v) for u,v in SITES])
    assert np.all(delta[:,3]>=.18*g/255-EPS)
    assert np.all(delta[:,3]<=.66*g/255+EPS)
    assert np.all(np.linalg.norm(delta[:,:3],axis=1)<=.14*np.sqrt(2)*1.5*g/255+EPS)
    norms = np.linalg.norm(delta[:,3])/4,np.linalg.norm(delta[:,:3])/4
    np.testing.assert_allclose(measured,norms,atol=EPS,rtol=0)


def evaluate(raw,coded,gate,model):
    first,second = [contrasts(checked(data,gate,model)) for data in (raw,coded)]
    if not np.any(gate):
        assert max(*first,*second)<=EPS
    return first,second


def report():
    intervals = {str(n):(a,b) for n,a,b,_ in certificate() if n<=20}
    intervals['control'] = (LEFT,F(161,1000))
    assert tuple(intervals)==DEPTHS
    lines = [HEADER]
    for depth,pair in intervals.items():
        rows = [analytic(h) for h in pair]
        raw = np.array([[float(t[2]) for t in row] for row in rows]).T
        codes = np.array([[t[3] for t in row] for row in rows]).T
        expected = [[1,1],[1,1]] if depth=='control' else [[1,0],[1,1]]
        np.testing.assert_array_equal(codes,expected)
        choices = (masks(pair,10),masks(pair,2),np.ones(2),np.zeros(2))
        fmt = lambda x:f'{x:.15e}'
        for tag,g in zip(GATES,choices,strict=True):
            for model in MODES:
                first,second = evaluate(raw,codes/255.,g,model)
                if depth=='control':
                    assert max(second)<=EPS
                else:
                    check_jump(codes,g,model,second)
                vals = [z for a,b in zip(first,second,strict=True) for z in (a,b,b-a)]
                verdict = 'yes' if decision(first,second) else 'no'
                lines.append(' '.join([depth,tag,*map(fmt,g),model,*map(fmt,vals),verdict]))
    return '\n'.join(lines)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report())
