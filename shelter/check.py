"""Prefit observations and downstream appearance. Training storm templates only."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'materials'))
from ice import evaluate, load_model
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'transition'))
from cell import advance

N, K = 96, 17
GRID = np.arange(K) / 16.
EXPOSURE = np.broadcast_to(GRID, (N, K))
MODEL = load_model()
UV = (np.indices((4, 4)).reshape(2, -1).T + .5) / 4


def weather(seed=41901):
    rng = np.random.default_rng(seed)
    def u(lo, hi):
        return rng.uniform(lo, hi, N)
    h = u(-.5, 1.5)
    start = np.stack([h, np.where(h < 0, u(0., .5), 0.)], 1)
    offshore = u(.03, .42)
    def segment(t, rain, seconds):
        return np.column_stack((offshore, np.broadcast_to(seconds, (N,)), t, u(1, 8),
                                u(-.4, .09), u(.1, .95), u(3, 17), rain,
                                u(55, 98), u(0, .08)))
    dry = np.zeros(N)
    prefix = np.stack([segment(u(-7, .5), dry, 3600) for _ in range(3)])
    wetcold = np.arange(N) % 2 == 0
    first = segment(np.where(wetcold, u(-8, -2), u(1, 5)), u(.4, 4), rng.integers(2, 10, N)*900)
    second = segment(np.where(wetcold, u(1, 5), u(-8, -2)), dry, rng.integers(2, 10, N)*900)
    tail = segment(u(-4, 2), dry, rng.integers(1, 5, N)*900)
    assert np.all(first[:,7] > 0) and np.all(second[:,7] == 0)
    return np.broadcast_to(start[:,None,:], (N,K,2)), prefix, (first, second, tail)


def step(q, block, seconds):
    weather = np.broadcast_to(block[:, None, :], (N,K,10))
    events = np.concatenate((weather[:,:,:1], EXPOSURE[:,:,None], weather[:,:,1:]), axis=2)
    return advance(q.reshape(-1,2), events.reshape(-1,11), seconds).reshape(N,K,2)


def smooth(x):
    x = np.clip(x,0.,1.)
    return x*x*(3-2*x)


def mm(q):
    return np.maximum(-q[...,0], 0.)


def packed(q):
    x = mm(q)
    signals = np.stack((smooth(x/1.25), np.minimum(x/10,1), .85*q[...,1]*smooth(x/1.6)), -1)
    return np.floor(255*signals + .5).astype(np.uint8)


def prefix_states(z, prefix, seconds):
    observations = []
    for b in prefix:
        z = step(z,b,seconds)
        observations.append(packed(z))
    return z, np.stack(observations,2)


def futures(z, suffix, seconds):
    a,b,c = suffix
    return np.stack([step(step(step(z,u,seconds),v,seconds),c,seconds) for u,v in ((a,b),(b,a))],2)


def classes(obs):
    # Coincidence of observations only, with pairs indexed by weather, observed site, candidate.
    matches = (obs[:,:,None] == obs[:,None,:]).all(axis=(-2,-1))
    size = matches.sum(2)
    assert size.min() >= 1
    lower_median = (matches.cumsum(axis=2) >= ((size+1)//2)[:,:,None]).argmax(axis=2)
    assert np.take_along_axis(matches, lower_median[...,None],axis=2).all()
    return matches, lower_median


def bounds(matches, x):
    # Targets are used only to diagnose indistinguishability after the fit.
    feasible = np.where(matches[:,:,:,None],x[:,None,:,:],np.nan)
    spread = (np.nanmax(feasible,2)-np.nanmin(feasible,2)).max(2)
    bound = abs(x - np.nanmedian(feasible, axis=2)).mean()
    sizes = matches.sum(2)
    return (sizes==1).mean(), sizes.mean(), (spread>.2).mean(), bound


def material(frost, gate, mode):
    n = frost.size
    a = evaluate(np.tile(UV, (n,1)),np.repeat(frost.ravel(),len(UV)),100,
                 np.repeat(gate.ravel(),len(UV)),MODEL,mode)
    assert np.isfinite(a).all()
    a = a.reshape(*frost.shape,len(UV),4)
    assert (a[gate==0] == [0,0,1,.09]).all()
    return a


def shade(scores, q):
    byte = packed(q).astype(float)/255
    true_frost = byte[...,2]
    film = smooth((byte[...,0]-.04)/.90)
    print('gate zero / partial / full', (film==0).sum(), ((film>0)&(film<1)).sum(), (film==1).sum())
    print('method      material       gated rough / normal degrees     all-ones rough / normal degrees')
    report = {}
    for gate in (film,np.ones_like(film)):
        target = material(true_frost,gate,'reference')
        for name,idx in scores.items():
            f = true_frost[np.arange(N)[:,None],idx]
            for mode in ('procedural','neural'):
                a = material(f,gate,mode)
                diff = np.linalg.norm(a[...,:3]-target[...,:3],axis=-1)
                degrees = np.degrees(2*np.arcsin(np.clip(.5*diff,0,1)))
                report.setdefault((name,mode),[]).extend([abs(a[...,3]-target[...,3]).mean(),degrees.mean()])
    for (name,mode),vals in report.items():
        print(f'{name:11} {mode:12} ' + ' '.join(f'{v:14.8f}' for v in vals))
    return report


def check_condition(wind):
    z, pre, post = weather()
    if not wind:
        pre[:,:,6] = 0.
    q0, obs = prefix_states(z,pre,0)
    last, i1 = classes(obs[:,:,-1:])
    full, i3 = classes(obs)
    assert (last | ~full).all()
    if not wind:
        assert full.all() and (i3==8).all()
    idx = {'nominal':np.full((N,K),8), 'last':i1, 'history':i3,
           'oracle':np.broadcast_to(np.arange(K),(N,K))}
    # Every candidate prediction equals its own forecast selected after fitting.
    # The true column index and future states are never passed to classes().
    goal = futures(q0,post,0)
    x = mm(goal)
    fine0, _ = prefix_states(z,pre,2)
    refined = mm(futures(fine0,post,2))
    print('\n' + ('wind' if wind else 'calm') + ' prefix')
    print('fraction unique, mean matching sites, fraction >.2 mm spread, min thickness MAE (mm)')
    for name, matches in (('last',last),('history',full)):
        print(f'{name:10}', ' '.join(f'{v:.8f}' for v in bounds(matches,x)))
    print('method     fetch MAE   thickness MAE   order gap MAE   thickness vs 2s (mm)')
    per_storm, sensitivity = {}, {}
    for name,col in idx.items():
        pred = x[np.arange(N)[:,None],col]
        errors = abs(pred-x)
        contrast = abs((pred[...,0]-pred[...,1]) - (x[...,0]-x[...,1]))
        per_storm[name] = errors.mean(axis=(1,2))
        sensitivity[name] = abs(pred-refined).mean()
        print(f'{name:10} {abs(GRID[col]-EXPOSURE).mean():.8f} {errors.mean():14.8f} '
              f'{contrast.mean():14.8f} {sensitivity[name]:14.8f}')
        if name=='oracle':
            assert errors.max()==0 and contrast.max()==0
    d = per_storm['history']-per_storm['last']
    draw = np.random.default_rng(41904).integers(0,N,(5000,N))
    lo,hi = np.quantile(d[draw].mean(1),[.025,.975])
    print(f'History minus last paired MAE (mm) {d.mean():+.8f} [{lo:+.8f}, {hi:+.8f}]')
    rendering = shade(idx,goal)
    if wind:
        gates = {'10 percent': -d.mean() >= .1*per_storm['last'].mean(),
                 '.005 mm': -d.mean() >= .005, 'upper below zero': hi < 0.,
                 'beats nominal': per_storm['history'].mean() < per_storm['nominal'].mean(),
                 '2s direction': sensitivity['history'] < sensitivity['last'],
                 'gated roughness': rendering['history','neural'][0]<rendering['last','neural'][0]}
        for label,success in gates.items():
            print(label, 'yes' if success else 'no')
        print('Decision:', 'eligible for development only' if all(gates.values()) else 'defer learning')
    else:
        assert np.all(d==0.)
        assert rendering['history','neural'] == rendering['nominal','neural']


if __name__=='__main__':
    print('Training templates only, 96 paired storm clusters, 17 hidden sites, two orders.')
    check_condition(False)
    check_condition(True)
    print('PASS calm ambiguity, grouping, truth lookup, signed contrast and exact zero-mask release.')
