from fractions import Fraction as Q
from math import sin,cos,sqrt
import numpy as np
from median_loss import independent,verify,decide
from normal_cost import losses

cases = 0
for normal in (True,False):
    for j in range(1,32):
        for gap in (.00001,.5,1.):
            p = Q(j,32)
            u,v = (np.array([(cos(theta),sin(theta),0.)]*16)
                   for theta in (0,gap)) if normal else (np.zeros(16),np.full(16,gap))
            fields = {0:u,1:v}
            d = 2*sin(gap/2) if normal else gap
            w = (1,0) if p>.5 else (0,1)
            weights = ({w:min(p,1-p)},{w:p*(1-p)})
            events = [(0,0,1.,float(p),0,1,None)]
            a,f,m = losses(float(p),d,normal,2*cos(gap/2) if normal else None)
            peak,mse = verify(fields,events,weights,normal,f,1)
            assert abs(peak-d)<1e-14 and abs(mse-m)<1e-14
            try:
                verify(fields,events,weights,normal,f+.01,1)
            except ArithmeticError:
                pass
            else:
                raise AssertionError('Bad lower control accepted')
            cases += 1
data = {2:(1.,.1),3:(.5,.04),4:(.4,.01)}
control = {'Midpoint':(1.,.06),4:(.9,.05),'One heat':(.7,.02),'Free':(.6,.03)}
score,choices = decide(data,control,Q(1,10**25),False)
assert score[0]==1 and abs(score[1]-.05)<1e-15
assert choices=={'Midpoint':'yes',4:'no','One heat':'no'}
print('PASS',cases,'moment checks and rejected corruptions, pooled decisions')
