from itertools import product
import numpy as np
from two_budget import allocate


def test():
    for values in product(range(3),repeat=6):
        cap=np.array(values[:4],float).reshape(2,2)
        gain=np.array(values[4:],float)
        feasible=[(a+c,b+d) for a,b in product(range(3),repeat=2)
                  for c,d in product(range(3),repeat=2)
                  if a<=cap[0,0] and b<=cap[1,0] and c<=cap[0,1] and d<=cap[1,1]
                  and a+b<=gain[0] and c+d<=gain[1]]
        for i,j in product(range(3),repeat=2):
            best=max(x+y for x,y in feasible if x<=i and y<=j)
            flow,cut=allocate(cap,np.array([i,j]),gain)
            assert best==flow.sum()==cut


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
