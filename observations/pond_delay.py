"""Fixed-quota sensitivity to the relation between measurement duration and weather."""
from itertools import combinations
from pathlib import Path
import runpy
import numpy as np
from preview_light import setup,images,compare,solver,block,surface,close,rms

HERE = Path(__file__).resolve().parent


def dynamic(cost,k,op):
    state = {0:0.}
    for a,b in cost:
        new = {}
        for i,current in state.items():
            for j,value in ((i,current+a),(i+1,current+b)):
                if j<=k:
                    new[j] = op(new.get(j,value),value)
        state = new
    return state[k]/len(cost)


def bound(cost,k):
    n = len(cost)
    order = np.argsort(cost[:,1]-cost[:,0],kind='stable')
    out = []
    for idx,op in [(order,min),(order[::-1],max)]:
        mask = np.zeros(n,dtype=bool)
        mask[idx[:k]] = True
        v = np.where(mask,cost[:,1],cost[:,0]).mean()
        assert np.isclose(v,dynamic(cost,k,op),atol=1e-24,rtol=1e-11)
        out.append(v)
    return out


def toy():
    a = np.array([[0.,-2.],[1.,-1.],[3.,4.],[-5.,2.]])
    for k in range(5):
        opts = [sum(row[int(i in subset)] for i,row in enumerate(a))/4
                for subset in combinations(range(4),k)]
        assert bound(a,k)==[min(opts),max(opts)]


def short(q,e,gate,shade,mode,center):
    vals = {}
    for t in (90,110,130,150):
        v = solver(0)(q.copy(),block(e,t))
        f = .85*v[:,1]*surface.smooth(surface.mm(v)/1.6)
        if mode=='byte':
            f = surface.packed(v)[:,2]/255.
        z = shade(surface.material(f,gate,'neural'))
        vals[t] = z[::2]-z[1::2]
    return np.stack([vals[90],vals[110],center,vals[130],vals[150]])


def residuals(x,y):
    base,_,_,fr,rf,avg = compare(x,y)
    out = []
    for step,v in ((1,fr),(-1,rf)):
        raw = np.empty_like(v)
        for lamp,t in enumerate((0,1,3,4)):
            early = t if step==1 else 4-t
            raw[...,lamp] = y[4-early,...,lamp]-x[early,...,lamp]
        close(v,raw)
        out.append(raw-base)
    close(avg-base,(out[0]+out[1])/2)
    return np.stack([*out,avg-base])


def stats(cost,humid):
    a,b = cost.T
    left = np.where(humid,b,a).mean()
    right = np.where(humid,a,b).mean()
    expected = (a.mean()+b.mean())/2
    low,high = bound(cost,82)
    assert np.isclose(expected,(left+right)/2,atol=1e-24,rtol=1e-11)
    assert low-1e-21<=min(left,right)<=max(left,right)<=high+1e-21
    return np.array([left,right,expected,low,high])


def main():
    toy()
    data,e,gate = setup()
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    humidity = e[::2,9]
    order = np.lexsort((np.arange(164),-humidity))
    humid = np.zeros(164,bool)
    humid[order[:82]] = True
    assert len(humidity)==164 and humid.sum()==82
    original = (HERE/'preview-light.txt').read_text().splitlines()
    print('policy frost metric humid dry random minimum maximum losses_short losses_long')
    for method,policy,a,b in data:
        if method!='learned':
            continue
        long_a = images(a,e,gate,shade)
        long_b = images(b,e,gate,shade)
        for mode in ('byte','raw'):
            x,y = long_a[mode],long_b[mode]
            xs = short(a,e,gate,shade,mode,x[2])
            ys = short(b,e,gate,shade,mode,y[2])
            slow,fast = residuals(x,y),residuals(xs,ys)
            costs = np.mean(np.stack([fast,slow],axis=-1)**2,axis=(2,3))
            assert costs.shape==(3,164,2)
            for j,name in enumerate(('FR','RF','average')):
                row, = [r.split() for r in original if r.startswith(f'learned {policy} {mode} {name} ')]
                close(rms(slow[j]),float(row[5]))
                print(policy,mode,name,*[f'{v:.10e}' for v in np.sqrt(stats(costs[j],humid))],'-','-')
            for j,name in enumerate(('FR','RF')):
                change = costs[2]-costs[j]
                print(policy,mode,'minus_'+name,*[f'{v:.10e}' for v in stats(change,humid)],
                      *(change>1e-24).sum(axis=0))


if __name__=='__main__':
    main()
