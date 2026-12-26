"""Invented cooling and tick cases, independent of the study grid."""
from decimal import Decimal as D, localcontext
import numpy as np
from repeat_save_score import graph,metrics
from repeat_save_audit import simulate
from repeat_save import countdown

with localcontext() as ctx:
    ctx.prec = 65
    a,b,dt,m = D(90),D(2),4,31
    centers = [(D(i)+D('.5'))/m for i in range(m)]
    times = [3600*(1+b*h/a).ln()/b for h in centers]
    edges,pred = graph(a,b,centers,times,dt)
    assert None in edges and edges[-1] is not None
    direct = simulate(np.array(centers,float),dt,m,float(a),float(b),edges)
    for k,v in [('Reference',times),('Once',times),('Repeat',pred),
                ('Clock',[countdown(int(t*10),dt) for t in times])]:
        np.testing.assert_allclose(direct[k],np.array(v,float),rtol=0,atol=1e-11)
    stats,errs,ticks = metrics([D(9),D(10)],[D(10),D(9)],D(1))
    assert stats==(-1,1,1,1,0,2,1) and ticks==[1,-1] and errs==[1,-1]
    broken = edges.copy()
    broken[-1] -= 1
    try:
        simulate(np.array(centers,float),dt,m,float(a),float(b),broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('Wrong next index went undetected')
print('Invented cooling graph, direct steps and signed tick ties passed')
