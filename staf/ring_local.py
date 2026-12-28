"""Examine individual sites before taking the maximum over the matched panel."""
from pathlib import Path
import runpy
import numpy as np
from ring_sites import signals,threshold

HERE = Path(__file__).resolve().parent
EPS = 1e-11


def measure(a,b):
    logs = np.log(a)-np.log(b)
    result = np.tanh(np.ptp(logs)/4)
    assert abs(result-threshold(a,b))<EPS
    return result


def inspect(label,history,a,b,previous):
    panel,sites = [],[]
    for m in (4,5):
        panel.append(measure(a[:,:m],b[:,:m]))
        sites.append(np.array([measure(x[:m],y[:m]) for x,y in zip(a,b,strict=True)]))
    assert previous[:2]==[label,history]
    raw = np.array(previous[4:],float).reshape(2,3)
    np.testing.assert_allclose(raw[:,1],panel,atol=6e-11,rtol=0)
    np.testing.assert_allclose(raw[:,2],np.max(sites,axis=1),atol=6e-11,rtol=0)
    ratio = a/b
    base,last = ratio[:,:4],ratio[:,4]
    low,high = last-base.min(axis=1),base.max(axis=1)-last
    near = np.minimum(abs(low),abs(high))<=EPS
    margin = min(last.min()-base.min(),base.max()-last.max())
    assert (margin<0)==(panel[1]>panel[0]) or abs(panel[1]-panel[0])<=EPS
    diff = sites[1]-sites[0]
    assert np.all(diff>=-EPS)
    grew = np.flatnonzero(diff>EPS)
    assert all(low[i]<0 or high[i]<0 for i in grew)
    hidden = sum(bool(np.any(np.delete(sites[1],i)>sites[1][i]+EPS)) for i in grew)
    winners = [np.flatnonzero(x>=x.max()-EPS) for x in sites]
    def fmt(indices):
        return ','.join(map(str,indices)) or '-'
    print(label,history,int((low<0).sum()),int((high<0).sum()),len(grew),hidden,
          '%.10e %.10e %.10e'%(np.median(diff),diff.max(),margin),
          *(fmt(w) for w in winners),fmt(np.flatnonzero(near)))


def main():
    study = runpy.run_path(str(HERE.parent/'acquisition/study.py'))
    rows = (HERE/'ring-sites.txt').read_text().splitlines()[1:-1]
    assert len(rows)==6
    model = study['load_model']()
    for i,rime in enumerate(study['observations']()[:,0,:].flat):
        a,b = [signals(study,study['evaluate'](study['UV'],.85*rime,0,1,model,mode))
               for mode in ('reference','neural')]
        inspect(('one','four','continuous')[i//2],('AB','BA')[i%2],a,b,rows[i].split())


if __name__=='__main__':
    print('schedule history below above grew hidden median max panel-margin winners4 winners5 near')
    main()
