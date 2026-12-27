"""Check captured solver calls and the actual material inputs before scoring."""
import numpy as np


def same(x,y,label):
    a,b = np.asarray(x),np.asarray(y)
    if a.shape != b.shape:
        raise ValueError(f'{label}: shape {a.shape} vs {b.shape}')
    bad = (a!=b) | ~np.isfinite(a)
    if bad.any():
        raise ValueError(f'{label}: index {np.argwhere(bad)[0].tolist()}')


def matched(start,events):
    n = len(start)
    if not n or n%2 or start.shape != (n,2) or events.shape != (n,4,11):
        raise ValueError('paired shapes')
    same(start[::2],start[1::2],'initial')
    same(events[::2],events[1::2][:,[0,2,1,3]],'weather order')
    if (np.any(events[::2,1,8]<=0) or np.any(events[::2,2,8]!=0)
            or np.any(events[:,:,2]<=0) or np.any(events[:,:,2]%480)
            or not np.isin(events[:,3,2],[1440,1920,2400,2880,3360]).all()):
        raise ValueError('wet, dry or duration')


class Capture:
    """Call through to an unmodified solver or material, keeping detached arguments."""
    def __init__(self):
        self.steps = []
        self.inputs = []

    def step(self,update,state,event,seconds):
        before = state.copy(),event.copy(),seconds
        result = update(state,event,seconds)
        self.steps.append((*before,result.copy()))
        return result

    def shade(self,evaluate,frost,gate,mode):
        self.inputs.append((frost.copy(),gate.copy(),mode))
        return evaluate(frost,gate,mode)


def signals(state):
    ice = np.maximum(-state[:,0],0.)
    def smooth(t):
        x = np.clip(t,0.,1.)
        return 3*x*x-2*x*x*x
    cover = np.floor(255*smooth(ice/1.25)+.5)
    frost = np.floor(216.75*state[:,1]*smooth(ice/1.6)+.5)
    return frost/255,smooth((cover/255-.04)/.90)


def verify(record,start,events,fine,coarse,path,timing,end,reference):
    """Accept a flat branch batch in generator order for exactly one trajectory."""
    matched(start,events)
    if path not in ('FF','CF','FC','CC') or timing not in ('early','late','target'):
        raise ValueError('path or timing')
    target = timing=='target'
    if target and path!='FF':
        raise ValueError('target must be FF')
    if len(record.steps)!=(4 if target else 5) or len(record.inputs)!=1:
        raise ValueError('call count')
    last = start
    for j,(state,event,dt,result) in enumerate(record.steps):
        tag = f'{path} {timing} call {j}'
        same(state,last,tag+' handoff')
        code = path[int(j>=3)]
        if dt!=(fine if code=='F' else coarse):
            raise ValueError(tag+' solver')
        expected = events[:,min(j,3)].copy()
        if j>=3 and not target:
            if (timing=='early') == (j==3):
                expected[:,2] = 480
            else:
                expected[:,2] -= 480
        same(event,expected,tag+' forcing')
        if (result.shape!=start.shape or not np.isfinite(result).all()
                or np.any((result[:,1]<0)|(result[:,1]>1))
                or np.any(result[result[:,0]>=0,1]!=0)):
            raise ValueError(tag+' invalid state')
        last = result
    same(end,last,'end')
    if target:
        same(end,reference,'unsplit reference')
    frost,gate,mode = record.inputs[0]
    if mode!='neural':
        raise ValueError('material mode')
    same(frost,signals(last)[0],'frost')
    expected_gate = signals(reference)[1]
    if gate.shape!=expected_gate.shape:
        raise ValueError('gate shape')
    bad = ~np.isfinite(gate) | (abs(gate-expected_gate)>1e-14)
    if bad.any():
        raise ValueError(f'gate: branch {np.flatnonzero(bad)[0]}')


def scalar_boundaries(propagate,start,events,records,indices):
    """For the two-second setting only. Check actual captured returns, including CF."""
    matched(start,events)
    if not indices or len(set(indices))!=len(indices):
        raise ValueError('missing or duplicate scalar branches')
    total = 0
    for branch in indices:
        for key in (('FF','target'),('CF','early'),('CF','late')):
            calls = records[key].steps
            if key[0]=='FF':
                state = start[branch]
                first = 0
            else:
                state = calls[2][3][branch]
                first = 3
            for i in range(first,len(calls)):
                _,forcing,seconds,result = calls[i]
                if seconds!=2:
                    raise ValueError('expected two seconds')
                e = forcing[branch]
                state = propagate(state,np.delete(e,1),e[1])
                np.testing.assert_allclose(state,result[branch],atol=1e-10,rtol=0,
                                           err_msg=f'{key} branch {branch} step {i}')
                total += 1
    return total
