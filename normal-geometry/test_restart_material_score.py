import numpy as np
from restart_material_score import evaluate

x = np.array([[0.,.25,.5,1.],[0.,.25,.5,.75],[0.,.25,.5,.5]])
g = np.ones_like(x)
g[:,1] = 0.
g[0,2] = 0.
active,n,r,both,ns,rs = evaluate(x,g)
assert active==[30,20,20]
assert n==r==both==(20,2)
for stats in (ns,rs):
    assert stats[0]>0 and stats[0]==2*stats[1]
zero = evaluate(x,g*0)
assert zero[0]==[None]*3 and zero[1:4]==((None,0),)*3
assert zero[4:]==((0.,)*4,)*2
print('Invented support masking, simultaneous changes and identical fields passed')
