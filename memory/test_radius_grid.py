"""Independent finite grid sandwich on invented inputs only."""
import numpy as np
from radius import curve, search

rng = np.random.default_rng(5238)
for k in range(6):
    h = rng.uniform(-3,3,64)
    b = rng.uniform(.39,.45,64)
    p,q = rng.uniform(0,1,(2,2))
    def F(x):
        # tanh via logistic identity. Keep roughness unscaled until averaging.
        f = np.asarray(x)[...,None]
        return f*(b+.1088*(2/(1+np.exp(-2*h-3.6*f))-1))
    def error(u,v,fu,fv,target):
        x,y = target
        return np.sqrt(((v-u)-(y-x))**2+
                       np.mean(((fv-fu)-(F(y)-F(x)))**2,axis=-1))
    grid = np.linspace(0,1,257)
    fg = F(grid)
    best = min(np.maximum(error(u,grid,fu,fg,p),error(u,grid,fu,fg,q)).min()
               for u,fu in zip(grid,fg))
    base,lo,hi,n,(u,v) = search(curve(h,b),p,q,limit=256)
    actual = max(error(u,v,F(u),F(v),t) for t in (p,q))
    assert abs(actual-(base+hi))<2e-11
    # Slope norm <= hypot(1,.45+.1088*2.8) < 1.26.
    # Two endpoint roundings of at most 1/512 each.
    assert base+lo <= best+1e-12
    assert best-1.26/256 <= base+hi
print('PASS six independent grid brackets and feasible radii')
