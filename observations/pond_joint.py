"""Look for one assignment reversing four paired comparisons at once."""
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from preview_light import setup,images
from pond_delay import short
from pond_pairing import scores
from pond_swap import MARGIN


def direct(left,right,mask):
    def sample(banks,reverse):
        lamps = []
        for j,k in enumerate((0,1,3,4)):
            idx = 4-k if reverse else k
            lamps.append(np.where(mask[:,None],banks[1][idx,...,j],banks[0][idx,...,j]))
        return np.stack(lamps)
    truth = np.moveaxis(right[0][2]-left[0][2],-1,0)
    def cost(a,b):
        d = sample(right,b)-sample(left,a)-truth
        return np.dot(d.ravel(),d.ravel())/d.size
    return np.array([cost(k,k)-cost(j,1-j) for k,j in product(range(2),repeat=2)])


def main():
    data,e,gate = setup()
    shade = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade']
    perm = np.argsort(-e[::2,9],kind='stable')
    a,b = next((a,b) for m,p,a,b in data if (m,p)==('learned','commit'))
    def sides(v,mode):
        long = images(v,e,gate,shade)[mode]
        return short(v,e,gate,shade,mode,long[2]),long
    for mode in ('raw','byte'):
        x,y = sides(a,mode),sides(b,mode)
        costs = np.stack([scores(u,v) for u,v in zip(x,y,strict=True)])
        gaps = np.stack([costs[:,i]-costs[:,j] for i,j in product(range(2),(2,3))])
        original = np.mean(np.hstack((gaps[:,1,perm[:82]],gaps[:,0,perm[82:]])),axis=1)
        diff = gaps[:,1]-gaps[:,0]
        def pick(d,r,k):
            left = perm[82-r:82]
            right = perm[82:82+r]
            drop = left[np.argsort(d[left],kind='stable')]
            add = right[np.argsort(-d[right],kind='stable')]
            if k is None:
                k = int((d[add]>d[drop]).sum())
            return drop[:k],add[:k]
        def score(drop,add):
            return original+(diff[:,add].sum(axis=1)-diff[:,drop].sum(axis=1))/164
        for j,row in enumerate(diff):
            for r,k in ([(82,None)] if mode=='raw' else [(82,3),(56,None)]):
                assert score(*pick(row,r,k))[j]<-MARGIN
        if mode=='raw':
            print('raw no reversal')
            continue
        for r,k in ((82,4),(57,None)):
            for index,obj in enumerate([*diff,diff.sum(axis=0)]):
                drop,add = pick(obj,r,k)
                value = score(drop,add)
                mask = np.zeros(164,bool)
                mask[perm[:82]] = True
                mask[drop] = False
                mask[add] = True
                assert mask.sum()==82
                checked = direct(x,y,mask)
                np.testing.assert_allclose(checked,value,rtol=0,atol=1e-16)
                if min(checked)>MARGIN:
                    print('radius',r,'objective',index,'exchanges',len(drop))
                    print('shorten',*sorted(drop))
                    print('lengthen',*sorted(add))
                    print('differences',*[f'{v:.10e}' for v in checked])
                    break
            else:
                print('radius',r,'unresolved')


if __name__=='__main__':
    main()
