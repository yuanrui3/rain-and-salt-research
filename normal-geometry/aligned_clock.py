"""Exact rational countdown test model for a single delayed event."""
from fractions import Fraction as Q
from math import ceil


def index(t,delay):
    if t<0 or delay<0:
        raise ValueError('Negative time')
    return ceil(10*(t+delay))-ceil(10*delay)


def estimate(j,delay,limit):
    if type(j)!=int or not 0<=j<=index(limit,delay):
        raise ValueError('Outside the liquid range')
    center = Q(2*(j+ceil(10*delay))-1,20)-delay
    return min(limit,max(Q(0),center))


def observation(j,delay):
    return (j+ceil(10*delay)+99)//100
