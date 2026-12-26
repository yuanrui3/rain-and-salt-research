from fractions import Fraction as Q
import numpy as np
from sweep_check import changed_segments,checked_peak
from layout import point,ONE,ZERO
from differences import history

a,b,c = [(i,1) for i in (3,2,1)]
steps = [[(0,a,b)],[(0,b,c),(1,b,c)]]
rows = history([a,b],steps)
cuts = [point(Q(i,3)) for i in (1,2)]
records = [(point(Q(1,2)),ZERO),(ONE,ONE)]
spans = list(changed_segments(cuts,steps,rows,records))
assert [len(d) for n,i,j,d in spans]==[0,0,1,2,0]
fields = {a:np.array([[0.],[1.]]),b:np.array([[.5],[.25]]),c:np.array([[0.],[.5]])}
assert checked_peak(fields,steps,rows,spans)==(.75,2,0,1,b,a)
spans[3][-1].pop(1)
try:
    checked_peak(fields,steps,rows,spans)
except AssertionError:
    pass
else:
    raise AssertionError('Missed altered observation')
print('PASS forward and reverse peaks, first maximizing site and dropped observation')
