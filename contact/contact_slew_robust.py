"""Uniform over possible extra readings with separate design and observer bounds."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from contact_slew_anchor import ROOT,code,constraints,stab,targets

PLAN = '2973ee44dd4f81325ce6fc33b5b063504d54b18a6470f98856f98c24d6bb9ea4'


def common(cases,group,s,radius):
    feasible = []
    for name,r,y,target in cases:
        intervals = constraints(y,r,target,group,s,radius)
        if intervals is not None:
            feasible.append(intervals)
    return feasible,stab([window for row in feasible for window in row])


def main():
    assert __debug__ and sha256((ROOT/'ContactSlewRobustPlan.md').read_bytes()).hexdigest()==PLAN
    cases = list(targets())
    print('group speed a h feasible size schedule zero_schedule protected')
    for group,s,a in product(('channel','reset'),(F(1,2),1,2,4),(0,F(1,2),1,2)):
        _,nominal = common(cases,group,s,a)
        for h in (0,1,2,None):
            cap = 20 if h is None else h+2*a
            feasible,best = common(cases,group,s,cap)
            protected = sum(all(any(l<=t<=u for t in nominal) for l,u in row)
                            for row in feasible)
            print(group,s,a,'free' if h is None else h,len(feasible),len(best),
                  code(best),code(nominal),protected)


if __name__=='__main__':
    main()
