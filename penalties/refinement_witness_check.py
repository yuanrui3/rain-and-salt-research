"""Locate one explicit byte difference in each previously identified tied class."""
from pathlib import Path
import numpy as np
from patch_sweep import endpoints, sweep
from patch_normal import fixture, load_model, family, forecast, material

model = load_model()
starts, _, events = fixture(model)
for line in Path(__file__).with_name('patch-refinement.txt').read_text().splitlines():
    if not line.startswith('tie '):
        continue
    _, tied, i, x, y = line.split()
    i, x, y = map(int, (i, x, y))
    z, e = starts[i], events['cold'][i]
    a, b, _ = endpoints(z, e)
    _, c = sweep(a,b)
    t, = np.flatnonzero(c[x] != c[y])
    _, gate = forecast(z, e, family(z))
    for mode in ['reference', 'neural']:
        table = material(mode, gate[t:t+1], model)[0]
        raw = table[c[[x,y],t]]
        encoded = np.empty_like(raw)
        encoded[:,:,:3] = (raw[:,:,:3]+1)/2
        encoded[:,:,3] = raw[:,:,3]
        u,v = np.floor(255*encoded+.5).astype(int)
        coords = np.argwhere(u != v)
        assert (not len(coords)) == (mode == tied)
        if len(coords):
            site, component = coords[0]
            print('family',i,'rows',x,y,'minute',t+1,'frost',*c[[x,y],t],
                  'tied',tied,'distinct',mode,'count',len(coords),
                  'first',site,'xyzR'[component],u[site,component],v[site,component])
