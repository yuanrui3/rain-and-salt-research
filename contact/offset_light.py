"""Exact second moment of linear shading under a uniform spherical cap."""
from math import sqrt
import numpy as np


def lamps():
    c = 1/sqrt(2)
    for sign in (-1,1):
        z = (1+c)/2 + sign*(1-c)/(2*sqrt(3))
        r = sqrt(1-z*z)
        for x,y in ((r,0),(0,r),(-r,0),(0,-r)):
            yield np.array([x,y,z])


def energy(v):
    c = 1/sqrt(2)
    b = (1+c+c*c)/3
    a = (1-b)/2
    return np.square(v) @ np.array([a,a,b])


def margin(n):
    if not np.allclose(np.linalg.norm(n,axis=-1),1,rtol=0,atol=1e-12):
        raise ValueError('Expected unit normals')
    m = float(np.min((n[...,2]-np.hypot(n[...,0],n[...,1]))/sqrt(2)))
    if not m > 1e-12:
        raise ValueError('Cannot guarantee front lighting')
    return m
