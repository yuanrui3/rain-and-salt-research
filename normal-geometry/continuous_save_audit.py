"""Partition by reference ticks, then split into pieces at code edges."""
import numpy as np
from repeat_save_audit import simulate


def pieces(cuts,bins):
    assert cuts[0]==bins[0]==0 and cuts[-1]==bins[-1]==1
    assert np.all(np.diff(cuts)>0) and np.all(np.diff(bins)>0)
    nodes = np.sort(np.r_[cuts,bins[1:-1]])
    widths = np.diff(nodes)
    assert widths.min()>1e-13 and abs(widths.sum()-1)<1e-14
    mid = (nodes[:-1]+nodes[1:])/2
    return nodes,widths,mid


def independent(dt,m):
    a = (20+33-.57)*3.6/306
    b = (11+.57)*3.6/(4186*.025)
    lo,hi = 0.,1.
    for _ in range(60):
        x = .5*(lo+hi)
        if 255*x*x*(3-2*x)<.5:
            lo = x
        else:
            hi = x
    wait = 1.25*hi*3600/a
    def time(h):
        return np.log1p(b*h/a)*3600/b
    def heat(t):
        return np.expm1(b*t/3600)*a/b
    cuts = np.r_[0.,heat(np.arange(np.floor(wait/10)+1,np.ceil((time(1)+wait)/10))*10-wait),1.]
    h = (np.arange(m)+.5)/m
    raw = (h+a/b)*np.exp(-b*dt/3600)-a/b
    edges = [None if x<=0 else int(x*m) for x in raw]
    out = {}
    for bins,names in [(np.arange(m+1)/m,('Once','Repeat')),
                       (np.r_[0.,heat(np.arange(1,np.ceil(time(1)*10))/10),1.],('Clock',))]:
        nodes,w,mid = pieces(cuts,bins)
        paths = simulate(mid,dt,m,a,b,edges)
        truth = paths['Reference']+wait
        ticks = np.ceil(truth/10)
        assert np.min(np.abs(truth-10*np.rint(truth/10)))>1e-10
        endpoint = time(nodes)
        for name in names:
            p = paths[name]
            obs = p+wait
            assert np.min(np.abs(obs-10*np.rint(obs/10)))>1e-10
            shift = np.ceil(obs/10)-ticks
            worst = max(abs(p-endpoint[:-1]).max(),abs(p-endpoint[1:]).max())
            out[name] = w[shift<0].sum(),w[shift>0].sum(),abs(shift).max(),worst
    return out
