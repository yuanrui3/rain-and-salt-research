"""Run an explicit batch of paired inputs. This module does not generate storms."""
import numpy as np
from trace_check import Capture, matched, verify
from metrics import PATHS


def simulate(update,start,events,fine,coarse,path,timing):
    record = Capture()
    z = start.copy()
    for e in events[:,:3].transpose(1,0,2):
        z = record.step(update,z,e.copy(),fine if path[0]=='F' else coarse)
    boundary = z.copy()
    blocks = [events[:,3].copy()]
    if timing!='target':
        remainder = blocks[0].copy()
        blocks[0][:,2] = 480
        remainder[:,2] -= 480
        blocks.append(remainder)
        if timing=='late':
            blocks.reverse()
    for block in blocks:
        z = record.step(update,z,block,fine if path[1]=='F' else coarse)
    return record,boundary,z


def decode(surface,record,z,gate):
    t = np.minimum(1.,surface.mm(z)/1.6)
    signal = .85*z[:,1]*t*t*(3.-2*t)
    frost = surface.packed(z)[:,2]/255.
    material = record.shade(surface.material,frost,gate.copy(),'neural')
    if material.shape!=(len(z),16,4) or not np.isfinite(material).all():
        raise ValueError('material layout')
    np.testing.assert_allclose(np.linalg.norm(material[:,:,:3],axis=2),1,atol=1e-12,rtol=0)
    if not np.all(material[gate==0]==[0,0,1,.09]):
        raise ValueError('closed material')
    fields = {name:x.reshape(-1,2,1,1) for name,x in
              [('ice',surface.mm(z)),('rime',z[:,1]),('continuous',signal),('packed',frost)]}
    fields['normal'] = material[:,:,:3].reshape(-1,2,16,3)
    fields['rough'] = material[:,:,3:].reshape(-1,2,16,1)
    return fields


def aligned(surface,actual,expected,label):
    for key,x,y in (('state',actual,expected),('bytes',surface.packed(actual),surface.packed(expected))):
        mismatch = (np.abs(x-y)>1e-10 if key=='state' else x!=y)
        if mismatch.any():
            raise ValueError(f'{label} {key}: branch and column {np.argwhere(mismatch)[0].tolist()}')


def collect(surface,update,start,events,fine,coarse):
    """Return the arrays for one setting, plus audit traces and boundary states."""
    matched(start,events)
    records,starts,ends,values = {},{},{},{}
    keys = [('FF','target')]+[(p,t) for p in PATHS for t in ('early','late')]
    for key in keys:
        path,timing = key
        rec,mid,end = simulate(update,start,events,fine,coarse,path,timing)
        if timing=='target':
            target = end.copy()
            gate = surface.smooth((surface.packed(target)[:,0]/255.-.04)/.90)
        values[key] = decode(surface,rec,end,gate)
        verify(rec,start,events,fine,coarse,path,timing,end,target)
        if path=='FF' and timing!='target':
            aligned(surface,end,target,'FF '+timing)
        if path[0] in starts:
            np.testing.assert_array_equal(mid,starts[path[0]])
        else:
            starts[path[0]] = mid
        if timing=='late' and (path[1]=='F' or coarse==60):
            aligned(surface,end,ends[path,'early'],path+' aligned')
        records[key],ends[key] = rec,end
    ref = values['FF','target']
    paths = {k:np.stack([[values[p,t][k] for t in ('early','late')] for p in PATHS]) for k in ref}
    return paths,ref,records,starts,ends,gate
