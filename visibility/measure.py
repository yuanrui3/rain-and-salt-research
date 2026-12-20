"""Locate loss of sensitivity between two pond updates and the material."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np

from steps import exact
from inputs import gate, rounded, smooth
from tables import summarize
from readout import evaluate
from verify import closed, verify

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/d) for d in ('transition','shelter')]
import cell
import rollout
import check as surface


def frozen(v):
    return Q.from_float(float(v))


def fixture():
    initial,events = rollout.generate('train')
    rows = np.isin(events[:,3,2],np.arange(24,57,8)*60)
    assert np.array_equal(rows[::2],rows[1::2]) and rows.sum()==328
    z,w = initial[rows],events[rows]
    assert np.array_equal(z[::2],z[1::2])
    assert np.array_equal(w[::2],w[1::2][:,[0,2,1,3,4]])
    assert (w[::2,1,8]>0).all() and (w[::2,2,8]==0).all()
    for event in w[:,:3].transpose(1,0,2):
        z = cell.advance(z,event,10)
    return z,w[:,3]


def replay(z,e):
    assert (e[:,2]>960).all() and (e[:,2]<=3360).all()
    assert (e[:,2]%480==0).all()
    reference = cell.advance(z,e,10)
    cover = surface.packed(reference)[:,0]
    g = surface.smooth((cover/255.-.04)/.90)
    gates = np.repeat(g[:,None],2,axis=1)
    endpoints = []
    for t in (np.full_like(e[:,2],480.),e[:,2]-480):
        first,second = e.copy(),e.copy()
        first[:,2],second[:,2] = t,e[:,2]-t
        mid = cell.advance(z,first,3600)
        endpoints.append(cell.advance(mid,second,3600))
    states = np.stack(endpoints,axis=1)
    depth = np.maximum(-states[...,0],0.)
    t = np.minimum(1.,depth/1.6)
    raw = .85*states[...,1]*t*t*(3-2*t)
    codes = surface.packed(states)[...,2]
    coeff = np.column_stack(cell.rates(e))
    records = []
    for i,(h,r) in enumerate(z):
        x = Q(8,60)
        y = Q(int(e[i,2]),3600)-x
        band,a,b = exact(frozen(h),frozen(r),*map(frozen,coeff[i]),x,y)
        p = max(-frozen(reference[i,0]),Q(0))
        assert 255*rounded(smooth(p*Q(4,5)))==int(cover[i])
        weight = gate(p)
        assert (weight==0)==closed(p)
        assert abs(float(weight)-g[i])<=1e-12
        for j,(u,v,s,f) in enumerate((a,b)):
            expected = (float(u),float(v),float(s),float(f))
            observed = (states[i,j,0],depth[i,j],states[i,j,1],raw[i,j])
            np.testing.assert_allclose(observed,expected,atol=1e-12,rtol=0)
            assert 255*rounded(f)==int(codes[i,j])
            assert (codes[i,j]==0)==(510*f<1)
        records.append((band,a,b,weight))
    arrays = tuple(v.reshape(-1,2,2) for v in (raw,codes/255.,gates))
    return records,arrays,depth.reshape(-1,2,2)


def check(thickness,fields,depth):
    def rows(name):
        return [s.split() for s in (ROOT/'penalties'/name).read_text().splitlines()]
    [ice] = [float(r[-1]) for r in rows('weather.txt') if r[:3]==['modes','coarse','ice']]
    assert abs(thickness[1][1]-ice)<=1e-10
    contrast = depth[:,0]-depth[:,1]
    drift = np.sqrt(np.mean((contrast[:,1]-contrast[:,0])**2))
    assert abs(thickness[1][1]-drift)<=1e-12
    stored = {r[1]:r[2:4] for r in rows('packing.txt') if r[0]=='coarse'}
    assert set(stored)=={'rough','normal'}
    for tag,values in stored.items():
        for byte,value in zip((True,False),values,strict=True):
            assert abs(fields[byte,False,'neural',tag][1]-float(value))<=1e-12


def emit(result,fields):
    states,reasons,thickness,factors = result
    print('band total depth rime either both')
    for band,counts in states.items():
        print(band,*(counts[k] for k in ('total','depth','rime','either','both')))
    print('same_raw',reasons['same'])
    for g in ('closed','open'):
        for code in ('tied','different'):
            print('changed_raw',g,code,reasons[g,code])
    def label(byte,opened):
        return ('byte' if byte else 'raw','open' if opened else 'reference')
    def stats(values):
        return [item for n,r in values for item in (n,f'{r:.13e}')]
    print('thickness',*stats(thickness))
    for key,values in factors.items():
        print('input',*label(*key),*stats(values))
    for (byte,opened,model,tag),values in fields.items():
        print('render',*label(byte,opened),'analytic' if model=='reference' else model,
              tag,*(f'{v:.13e}' for v in values),*('resolved' if v>1e-12 else
                                                    'unresolved' for v in values))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    records,arrays,depth = replay(*fixture())
    result = summarize(records)
    verify(records,result)
    fields = evaluate(*arrays,surface.material)
    check(result[2],fields,depth)
    emit(result,fields)
