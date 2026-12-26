"""Invented rational transitions. No cooling model or scored traces."""
from fractions import Fraction as Q
from itertools import product
from joint import combine,project


def reject(chains,error):
    try:
        combine(chains)
    except error:
        return
    raise AssertionError('Invalid join accepted')


a,b,c,d = [Q(i,5) for i in range(1,5)]
reject([[(a,b,[0])],[(b,c,[2])]],ArithmeticError)
reject([[(a,c,[1])],[(b,b,[1])]],ArithmeticError)
reject([[(a,b,[1])],[(a,b,[2])]],ArithmeticError)
reject([[(a,a,[0]),(a,a,[1])]],ArithmeticError)
reject([[(c,d,[0]),(a,b,[0])]],ArithmeticError)
reject([[(Q(0),a,[1])]],ArithmeticError)
reject([[(a,Q(1),[1])]],ArithmeticError)
reject([[(float(a),b,[0])]],TypeError)
for indices in ([],[3,3],[-1],[721]):
    reject([[(a,b,indices)]],ValueError)
assert combine([[(a,b,[0])],[(c,d,[720])]])==([{(0,0)},{(1,720)}],0)

# An independent oracle compares physical sample points. Equality belongs
# to the lower class, so crossing a cut changes the following sample.
count = 0
for masks in product(range(8),repeat=4):
    chains = [[],[],[]]
    for t,mask in zip([a,b,c,d],masks,strict=True):
        for branch in range(3):
            if mask & (1<<branch):
                chains[branch].append((t,t,[0,1] if t==b else [0]))
    path,shared = combine(chains)
    def state(x):
        return {(i,k):sum(t<x and k in obs for t,_,obs in chain)
                for i,chain in enumerate(chains) for k in range(2)}
    samples = [state(x) for x in [Q(0),a,b,c,d,Q(1)]]
    oracle = [{k for k in l if l[k]!=r[k]} for l,r in zip(samples,samples[1:]) if l!=r]
    assert path==oracle
    assert shared==sum(m.bit_count()>1 for m in masks)
    for i,chain in enumerate(chains):
        assert project(path,i)==[{(i,k) for k in obs} for _,_,obs in chain]
    count += 1
print(count,'invented three-branch joins and projections verified')
