"""Integrated Hamming losses for ordered symbol runs in one fixed bin."""
from fractions import Fraction as Q
from bisect import bisect_left


def losses(left,right,by_time):
    if not left<right:
        raise ValueError('Empty bin')
    point = Q(left+right,2)
    midpoint = optimal = Q(0)
    for cuts in by_time:
        edges = [left,*cuts,right]
        lengths = [b-a for a,b in zip(edges,edges[1:])]
        if min(lengths)<=0:
            raise ValueError('Need strictly ordered interior changes')
        midpoint += right-left-lengths[bisect_left(cuts,point)]
        optimal += right-left-max(lengths)
    return midpoint,optimal
