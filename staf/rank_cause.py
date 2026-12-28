"""Pointwise ablations at the observed common-gain boundary."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import runpy
import numpy as np
from rank_time import TIMES
from ring_phase import build
from ring_decode import make

G = F(45035996273704960000,45004052844647550063)


def tag(i):
    return i%96//6,i%6//2,i%2,TIMES[i//96]


def main():
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    rime = study['observations']()
    times = [120]+[120+t for t in study['OFFSETS']]
    model = study['load_model']()
    facts = [build(study,model,rime[:,times.index(t),:],s)
             for t in TIMES for s in range(16)]
    x = np.array([[make(arr[h,k])[2] for arr in facts for k in range(6)] for h in range(2)],dtype=object)
    i,j = 47,4*96+42
    for g,m in product([F(1),G],[255,511,0]):
        print('gain',g,'levels',m)
        z = x*g
        if m:
            z = np.fromiter((int(v*m+F(1,2)) for v in z.flat),int).reshape(z.shape)
        match = np.ones((480,480),bool)
        witness = []
        for p in sorted(range(80),key=lambda k:k%5==4):
            a,b = z[0,:,p],z[1,:,p]
            if m:
                allowed = [sum(1<<k for k in range(l,u+1)) for l,u in a.tolist()]
                other = [sum(1<<k for k in range(l,u+1)) for l,u in b.tolist()]
                for u,v in zip(*np.nonzero(match)):
                    assert bool(allowed[u]&other[v])==(max(a[u,0],b[v,0])<=min(a[u,1],b[v,1]))
            u,v = np.nonzero(match)
            match[u,v] &= np.maximum(a[u,0],b[v,0])<=np.minimum(a[u,1],b[v,1])
            if max(a[i,0],b[j,0])>min(a[i,1],b[j,1]):
                witness.append(p)
            elif m:
                code = int(max(a[i,0],b[j,0]))
                for l,r in [x[0,i,p],x[1,j,p]]:
                    assert 2*code-1<=2*m*g*r and 2*m*g*l<2*code+1
                    if g==G and m==255 and 2*m*g*r==2*code-1:
                        print('half_step',p//5,p%5,code)
            if p in (78,79):
                hits = list(zip(*np.nonzero(match)))
                descriptors = [sum((a==b)<<q for q,(a,b) in enumerate(zip(tag(u),tag(v)))) for u,v in hits]
                counts = [sum(bits&req==req for bits in descriptors) for req in range(16)]
                ids = {(u%96,v%96) for u,v in hits}
                first = 'none'
                if hits:
                    u,v = hits[0]
                    first = f'{TIMES[u//96]}/{TIMES[v//96]}:{u%96}/{v%96}'
                print('lamps',p-74,'untimed',len(ids),'first',first,'separators',len(witness),'counts',*counts)


if __name__=='__main__':
    main()
