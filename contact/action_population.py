"""Full-bank means and contributions from disjoint information regimes."""
from pathlib import Path
from itertools import product
from math import isclose
import numpy as np
from action_positive import EDGES,material,prepare,overlap,ACTIONS,CHANNELS,close

N = len(EDGES)*32
LABELS = ['id']+[a+'_'+c for a,c in product(ACTIONS,CHANNELS)]


def collect(seed):
    coords = np.array([(a,b,i,j) for a,b in EDGES for i in range(17)
                       for j in range(17) if abs(i-j)==1]).T
    sides = []
    for mode in ('neural','reference'):
        x,y,_,_,distances = prepare(material(mode,seed),*coords)
        common = overlap(x,y,2,3)
        sides.append((common,distances.reshape(N,-1)))
    (p,d),(q,e) = sides
    assert np.array_equal(d[:,::3],e[:,::3])
    masks = [(p==0)&(q==0),(p==0)&(q>0),(p>0)&(q==0),
             (p>0)&(p==q),(p>0)&(q>0)&(p!=q)]
    assert np.all(np.sum(masks,axis=0)==1)
    blocks = np.zeros((5,2,len(LABELS)))
    for g,mask in enumerate(masks):
        for m,(h,z) in enumerate(sides):
            blocks[g,m,0] = int(h[mask].sum())/250
            blocks[g,m,1:] = (h[mask,None]*z[mask]).sum(axis=0)/500
    assert not blocks[0].any() and not blocks[1,0].any() and not blocks[2,1].any()
    assert np.all(blocks>=0)
    return np.sum(masks,axis=1),blocks


def direction(x,y):
    return 0 if close(x,y) else (1 if x>y else -1)


def main():
    rows = [r.split() for r in (Path(__file__).parent/'action-positive.txt').read_text().splitlines()]
    for seed in (142,251):
        sizes,values = collect(seed)
        archive = [r for r in rows if r[1:4]==[str(seed),'2','3']]
        bank, = [list(map(int,r[4:])) for r in archive if r[0]=='bank']
        assert list(sizes)==bank[:4]+[sum(bank[4:])]
        print('sizes',seed,*sizes)
        prior = {r[4]+'_'+r[5]:float(r[-1]) for r in archive if r[0]=='loss'}
        prior['id'], = [float(r[-1]) for r in archive if r[0]=='mean_id_delta']
        for j,key in enumerate(LABELS):
            terms = values[:,:,j]/N
            both = terms.sum(axis=0)
            selected = values[-1,:,j]/sizes[-1]
            delta = terms[:,0]-terms[:,1]
            assert delta[1]<=0<=delta[2]
            assert isclose(selected[0]-selected[1],prior[key],rel_tol=1e-11,abs_tol=1e-23)
            assert isclose(sum(delta),both[0]-both[1],rel_tol=1e-11,abs_tol=1e-23)
            print('means',seed,key,direction(*selected),direction(*both),
                  *(f'{v:.12e}' for v in [*selected,*both,*delta]))


if __name__=='__main__':
    main()
