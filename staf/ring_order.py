"""Finite history sets under material and physical schedule uncertainty."""
from pathlib import Path
from itertools import combinations
import runpy
import numpy as np
from ring_sites import signals,threshold

ROOT = Path(__file__).resolve().parent
EPS = 1e-11


def panels():
    study = runpy.run_path(str(ROOT.parent/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    out = {}
    for j,h in enumerate(('AB','BA')):
        for i,s in enumerate(('1','4','C')):
            for mode in ('reference','neural'):
                uv = study['UV']
                y = study['evaluate'](uv,.85*rime[i,j],0,1,model,mode)
                out[h+s+mode[0]] = signals(study,y)
    assert len(out)==12 and all(x.shape==(16,5) for x in out.values())
    return out


def scores(data,m):
    values = {}
    for k,a in data.items():
        assert threshold(a[:,:m],a[:,:m])==0
    for i,(x,y) in enumerate(combinations(data,2)):
        a,b = data[x][:,:m],data[y][:,:m]
        result = threshold(a,b)
        logs = (np.log(a)-np.log(b)).ravel()
        independent = np.tanh(np.max(np.abs(np.subtract.outer(logs,logs)))/4)
        assert abs(independent-result)<EPS
        assert abs(threshold((i+1)*a,b/(i+2))-result)<EPS
        values[x,y] = result
    assert len(values)==66
    prior = (ROOT/'ring-sites.txt').read_text().splitlines()[1:-1]
    assert len(prior)==6
    for line in prior:
        s,h,*_ = line.split()
        key = h+dict(one='1',four='4',continuous='C')[s]
        assert abs(values[key+'r',key+'n']-float(line.split()[5 if m==4 else 8]))<6e-11
    return values


def report(m,values):
    def show(name,group,count,select):
        assert len(group)==count
        limit = select(group.values())
        winners = [a+'/'+b for (a,b),v in group.items() if abs(v-limit)<=EPS]
        print(m,name,count,'%.12f'%limit,*winners)
        return limit
    within = {k:v for k,v in values.items() if k[0][:2]==k[1][:2]}
    cross = {k:v for k,v in values.items() if k not in within}
    same = show('matched',{(a,b):v for (a,b),v in cross.items() if a[2:]==b[2:]},6,min)
    source = show('free-source',{(a,b):v for (a,b),v in cross.items() if a[2]==b[2]},12,min)
    schedule = show('free-schedule',{(a,b):v for (a,b),v in cross.items() if a[3]==b[3]},18,min)
    both = show('free-both',cross,36,min)
    assert both<=min(source,schedule)<=max(source,schedule)<=same
    maximum = show('within',within,30,max)
    print(m,'gap %.12f'%(both-maximum))


if __name__=='__main__':
    data = panels()
    four,five = [scores(data,m) for m in (4,5)]
    assert all(five[k]>=v-EPS for k,v in four.items())
    report(4,four)
    report(5,five)
