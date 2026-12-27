"""Fault injection on invented inputs. Does not call a weather generator."""
from copy import deepcopy
import numpy as np
from trace_check import Capture, verify


def fixture(path,timing):
    start = np.array([[-.34,.29],[-.34,.29],[-.58,.41],[-.58,.41]])
    e = np.zeros((4,4,11))
    e[:,:,2] = [480,960,1440,1920]
    e[2:,3,2] = 3360
    e[:,1,8] = .55
    e[1::2] = e[::2][:,[0,2,1,3]]
    rec = Capture()
    x = start.copy()
    def update(x,b,dt):
        return x+np.column_stack((-.01*(1+b[:,8]),b[:,2]*.000001))
    for j,event in enumerate(e.transpose(1,0,2)):
        dt = {'F':10,'C':3600}[path[0 if j<3 else 1]]
        if j<3 or timing=='target':
            x = rec.step(update,x,event,dt)
        else:
            first,second = event.copy(),event.copy()
            first[:,2] = 480 if timing=='early' else event[:,2]-480
            second[:,2] -= first[:,2]
            x = rec.step(update,x,first,dt)
            x = rec.step(update,x,second,dt)
    ref = x.copy()
    if timing!='target':
        ref[:,0] -= .09
    def smooth(t):
        a = np.clip(t,0,1)
        return a*a*(3-2*a)
    frost = np.floor(.5+255*.85*x[:,1]*smooth(-x[:,0]/1.6))/255
    gate = smooth((np.floor(255*smooth(-ref[:,0]/1.25)+.5)/255-.04)/.90)
    rec.shade(lambda f,g,m: f*g,frost,gate,'neural')
    return [rec,start,e,10,3600,path,timing,x,ref]


def run():
    for path in ('FF','CF','FC','CC'):
        for timing in ('early','late'):
            verify(*fixture(path,timing))
    verify(*fixture('FF','target'))
    base = fixture('CF','early')
    def reject(label,mutate):
        case = deepcopy(base)
        mutate(case)
        try:
            verify(*case)
        except ValueError as exc:
            assert label in str(exc),str(exc)
        else:
            raise AssertionError(label)
    reject('weather order',lambda a:a[2].__setitem__((1,1,8),.2))
    reject('solver',lambda a:a.__setitem__(3,60))
    reject('forcing',lambda a:a.__setitem__(6,'late'))
    reject('forcing',lambda a:a[0].steps[4][1].__setitem__((2,7),4.))
    for col in (0,1):
        reject('handoff',lambda a:a[0].steps[3][0].__setitem__((1,col),0.))
    reject('gate',lambda a:a[8].__setitem__((0,0),-.99))
    reject('gate',lambda a:a[0].inputs[0][1].__setitem__(1,np.nan))
    reject('frost',lambda a:a[0].inputs[0][0].__setitem__(3,.5))
    reject('call count',lambda a:a[0].steps.pop())
    reject('end',lambda a:a[7].__setitem__((0,1),.99))
    print('PASS nine invented traces and eleven injected faults')


if __name__=='__main__':
    run()
