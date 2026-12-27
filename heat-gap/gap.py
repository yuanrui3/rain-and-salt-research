"""Exact scalar heat-gap filtering under free common additive forcing."""
from fractions import Fraction as F


def filter_gap(initial,steps):
    """Steps contain b times hours and an optional end-of-step thickness interval.

    Return None for infeasibility, otherwise the terminal bounds and two
    direct heat witnesses. The first heat in each pair is the colder one.
    """
    low,high = map(F,initial)
    if not 0<=low<=high:
        raise ValueError('ordered nonnegative starting bounds required')
    trace = []
    for factor,interval in steps:
        c = F(factor)
        if c<0:
            raise ValueError('negative damping')
        if interval is None:
            lo,hi = F(0),high
        else:
            lo,hi = map(F,interval)
            if hi<lo:
                raise ValueError('reversed observation bounds')
            lo,hi = max(F(0),lo),min(high,hi)
        if lo>hi:
            return None
        a = max(low,lo)
        b = high
        low = (a+c*lo)/(1+c)
        high = (b+c*hi)/(1+c)
        trace.append((c,a,b,lo,hi,low,high))

    def witness(goal):
        reverse = []
        for c,a,b,lo,hi,left,right in reversed(trace):
            t = (goal-left)/(right-left) if right>left else F(0)
            ice = lo+t*(hi-lo)
            reverse.append((c,ice))
            goal = a+t*(b-a)
        cold,warm = F(0),goal
        history = []
        for c,ice in reversed(reverse):
            pulse = -ice-cold
            def step(h):
                x = h+pulse
                return x/(1+c) if x>0 else x
            cold,warm = step(cold),step(warm)
            history.append((pulse,cold,warm))
        return goal,history

    return (low,high),witness(low),witness(high)
