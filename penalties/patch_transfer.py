"""Freeze phase-zero subsets, then transfer only their coordinates."""
import numpy as np
from codes import UV,evaluate
from patch_read import N,P,MODES,load_model,data,masks,optimum,combine
from patch_bias import patterns,solve,compatible,ALL,score


def freeze(model):
    tabs = [data(m,model) for m in MODES]
    bits = [masks(t,slice(3,4),1)[0] for t in tabs]
    clean = optimum(combine(*bits))
    fixed = {'clean':[(s,sum(1<<i for i in s)) for s in clean]}
    tables = [patterns(t,1)[:,3:] for t in tabs]
    for key in ('shared','local'):
        stats,options = solve(tables,key=='local')
        assert all(row[0]==0 for row in stats)
        fixed[key] = options
    assert [len(opts) for opts in fixed.values()]==[11,5,6]
    return fixed


def target(model,mode,phase):
    uv = np.tile(UV,(N,1))
    levels = np.repeat(np.arange(N)/255,P)
    v = evaluate(uv,levels,phase,1,model,mode)
    return np.floor(v*255+.5).astype(int).reshape(N,P,4)


def matches(m,key,v):
    if key=='clean':
        return (m[:,0,4]&v)==v
    return compatible(m,key=='local',v)


def main():
    model = load_model()
    fixed = freeze(model)
    cells = {(p,r):patterns(target(model,r,p),1)[:,3:] for p in (142,251) for r in MODES}
    for key,options in fixed.items():
        results = []
        for (p,r),m in cells.items():
            full = score(matches(m,key,ALL))[:2]
            metrics = np.array([score(matches(m,key,v))[:2] for s,v in options])
            results.append(metrics)
            print(key,p,r,*full,*metrics[0],*metrics.max(axis=0))
        rows = np.array(results)
        good = rows[:,:,0]==0
        print(key,'both',*good.reshape(2,2,-1).all(axis=1).sum(axis=1),good.all(axis=0).sum())
        for (s,v),a,g in zip(options,good.sum(axis=0),rows[:,:,1].max(axis=0)):
            print(key,','.join(map(str,s)),a,g)


if __name__=='__main__':
    main()
