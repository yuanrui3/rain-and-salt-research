"""Finite decreasing restart graph and exact tenth-second clock updates."""
from decimal import Decimal as D


def remaining(edges,terminal,interval):
    if len(edges)!=len(terminal) or interval<=0:
        raise ValueError('Invalid graph')
    times = []
    for i,(j,t) in enumerate(zip(edges,terminal,strict=True)):
        if j is None:
            if not 0<=t<=interval:
                raise ValueError(f'Invalid terminal at {i}')
            times.append(t)
        elif type(j)!=int or not 0<=j<i:
            raise ValueError(f'Nondecreasing edge at {i}')
        else:
            times.append(interval+times[j])
    return times


def countdown(index,seconds):
    if type(index)!=int or index<0 or type(seconds)!=int or seconds<=0:
        raise ValueError('Invalid countdown')
    elapsed,tail = divmod(index,10*seconds)
    return D(elapsed*seconds)+(D(tail)+D('.5'))/10
