"""Scalar spatial, event and wave checks independent of the vector routines."""
from math import cos, sin, tanh, hypot, tau
import numpy as np

POINTS = [(x, y) for x in range(-8, 9) for y in range(-6, 7)]
WAVES = [(3.1, 1.7, .44), (-1.9, 5.7, -.32), (7.9, -2.3, .18), (6.4, 8.2, .26)]
PHASE = np.random.default_rng(100).uniform(0., tau, 4)


def inside(x, y):
    return 4*x*x + 9*y*y <= 144


def thickness(x, y, time, contact):
    if time >= 14:
        return 0.
    base = 4 if y >= 0 else 0
    added = 8 if contact and time >= 3 and inside(x, y) else 0
    divisor = 2 if time >= 7 and x <= 0 else 1
    return max(0, (base + added)//divisor - max(0, time-8))/16


def surface(x, y, amount):
    if amount == 0:
        return (0., 0., 1., .09)
    u, v = (2*x+17)/34, (2*y+13)/26
    height, dx, dy = 0., 0., 0.
    angles = []
    for (a, b, weight), phase in zip(WAVES, PHASE, strict=True):
        angle = tau*(a*u+b*v)+phase
        angles.append(angle)
        height += weight*cos(angle)
        gradient = weight*sin(angle)/hypot(a, b)
        dx += a*gradient
        dy += b*gradient
    ridge = tanh(3.2*height + 1.8*amount - .9)
    scale = .65 + .73*(1-ridge*ridge)
    detail = .68*ridge + .22*cos(angles[2])*sin(angles[0])
    def residual(value):
        return amount * max(-1.5, min(1.5, value))
    nx, ny = .14*residual(dx*scale), .14*residual(dy*scale)
    length = hypot(nx, ny, 1.)
    rough = .09 + .42*amount + .16*residual(detail)
    return nx/length, ny/length, 1./length, min(1., max(.04, rough))


def oracle(time):
    states = [[thickness(x, y, time, contact) for x, y in POINTS]
              for contact in (False, True)]
    outputs = [[surface(x, y, z) for (x, y), z in zip(POINTS, row, strict=True)]
               for row in states]
    return np.array(states), np.array(outputs)
