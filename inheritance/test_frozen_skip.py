"""One lane at a time, iterating without cap groups."""
from math import floor,fsum,hypot
import numpy as np
import frozen_skip as fs


def audit(z,e,policy,logs,cost,target,fields,scores):
    active = padded = 0
    for t in (0,1):
        counts = np.zeros((328,5),dtype=int)
        for i,(initial,events) in enumerate(zip(z,e,strict=True)):
            h,r = map(float,initial)
            intervals = list(events[:3].copy())
            suffix = events[3].copy()
            cut = suffix[2]-480 if t else 480
            for d in (cut,suffix[2]-cut):
                chunk = suffix.copy()
                chunk[2] = d
                intervals.append(chunk)
            for j,event in enumerate(intervals):
                a,b,goal,rate = [float(y[0]) for y in fs.rates(event[None,:])]
                length = int(event[2])
                cold = max(h,h+a*length/3600)<=0
                limit = 3600 if policy=='base' or (policy=='selective' and cold) else 1800
                assert limit==logs[t][j][1][i]
                while length:
                    seconds = min(limit,length)
                    length -= seconds
                    dt = seconds/3600
                    h += a*dt
                    if h>=0:
                        h /= 1+b*dt
                        r = 0.
                    else:
                        r += min(rate*dt,1.)*(goal-r)
                    counts[i,j]+=1
                assert max(abs(logs[t][j][0][i]-[h,r]))<=1e-10
            u = max(0.,min(1.,-h/1.6))
            byte = floor(.5+255*.85*r*(3*u*u-2*u**3))
            assert fields[t]['packed'][i,0,0]==byte/255.
        active += int(counts.sum())
        padded += sum(164*int(counts[o::2].max(axis=0).sum()) for o in (0,1))
        for k,y in fields[t].items():
            truth = target[k]
            values = []
            for i in range(0,328,2):
                for j in range(y.shape[1]):
                    values.append(hypot(*((y[i,j]-truth[i,j])-(y[i+1,j]-truth[i+1,j]))))
            assert abs(fsum(values)/len(values)-scores[k][t])<=1e-9
    assert (active,padded)==cost


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tiny = np.spacing(1.)
    for h,a,want in [(0,0,3600),(tiny,-1,1800),(-1,1,3600),
                     (-1,1+tiny,1800),(-1,1-tiny,3600),(0,tiny,1800)]:
        assert fs.choose(h,a,1)==want
    from pathlib import Path
    from io import StringIO
    from contextlib import redirect_stdout
    buf = StringIO()
    with redirect_stdout(buf):
        fs.run(audit)
    article = Path(__file__).with_name('FrozenSkip.md').read_text()
    lines = buf.getvalue().splitlines()
    for row,label in zip(lines[:3],('Hourly','Half-hour','Selective'),strict=True):
        policy,active,padded,ice,*rest = row.split()
        cols = [label,active,padded,f'{1000*float(ice):.6f}']+[f'{float(x):.8f}' for x in rest]
        assert article.splitlines().count('| '+' | '.join(cols)+' |')==1
    assert lines[-1]=='changed frost material 222 218'
    assert max(map(float,lines[-2].split()[3:]))<=1e-10
    print(buf.getvalue(),end='')
