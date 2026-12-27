"""Shared reference calibration. All inputs and outputs are rational."""
from fractions import Fraction as F

GROUPS = dict(common='aaaa', history='abab', schedule='aabb', free='abcd')
BUDGETS = tuple(F(i,100) for i in (0,1,2,5,10))


def bounds(groups, budget, left=(0,0), right=(F(1,10),0)):
    assert len(groups)==4 and 0 <= budget <= 1
    constant = sum(y*y-x*x for x,y in zip(left,right,strict=True))
    coeff = dict.fromkeys(groups,0)
    for key,row in zip(groups,((-1,-2),(2,1),(1,2),(-2,-1)),strict=True):
        coeff[key] += 2*sum((x-y)*v for x,y,v in zip(left,right,row,strict=True))
    rate = sum(map(abs,coeff.values()))
    tie = F(abs(constant),rate) if rate else (None if constant else F(0))
    if tie is not None and tie > 1:
        tie = None
    return constant-budget*rate,constant+budget*rate,tie


if __name__ == '__main__':
    for name,groups in GROUPS.items():
        for budget in BUDGETS:
            print(name,budget,*bounds(groups,budget))
