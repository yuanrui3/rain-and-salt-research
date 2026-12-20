"""Exact three-band tests with one free positive gain per observation."""
from fractions import Fraction as Q
from itertools import permutations
from math import prod

# Each tuple gives the order of the numerators in a cyclic ratio product.
CYCLES = ((0,1), (0,2), (1,2), (0,1,2), (0,2,1))
SCALE = 10**6


def edges(cycle):
    return tuple(zip(cycle, cycle[1:]+cycle[:1]))


def factor(tolerance):
    d = Q(tolerance)
    if not 0 <= d < 1:
        raise ValueError('invalid relative tolerance')
    return (1+d)/(1-d)


def witness(rows, delta):
    """Solve the row inequalities directly without computing any band ratios.

    With t_i the reciprocal gain, require L_ij t_i <= c_j <= U_ij t_i.
    Propagate the lower bounds for t and c successively. A simple path
    between bands can visit only three bands. A strict improvement on
    the third sweep requires a cycle with product greater than one.
    """
    d = Q(delta)
    if not 0 <= d < 1:
        raise ValueError('invalid tolerance')
    colour = (Q(1),)*3
    for _ in range(3):
        inv = [max(c/((1+d)*v) for c,v in zip(colour,y,strict=True)) for y in rows]
        nxt = tuple(max(colour[j], max((1-d)*y[j]*t for y,t in zip(rows,inv,strict=True)))
                    for j in range(3))
        if nxt == colour:
            shape = tuple(c/colour[0] for c in colour)
            gains = tuple(colour[0]/t for t in inv)
            for y,g in zip(rows,gains,strict=True):
                assert g > 0 and all(abs(g*c-v) <= d*v for c,v in zip(shape,y,strict=True))
            return shape, gains
        colour = nxt
    return None


class Group:
    """Rows must be in source order. Indices in the certificate are local to this group."""
    def __init__(self, values):
        self.rows = [tuple(map(Q,row)) for row in values]
        if not self.rows or any(len(r) != 3 or min(r) <= 0 for r in self.rows):
            raise ValueError('expected one or more positive triples')
        self.ratio = {}
        self.source = {}
        for j,k in permutations(range(3),2):
            ratios = [y[j]/y[k] for y in self.rows]
            self.ratio[j,k] = max(ratios)
            self.source[j,k] = ratios.index(self.ratio[j,k])
        self.products = tuple(prod(self.ratio[e] for e in edges(c)) for c in CYCLES)
        # Sixth powers of the geometric means allow exact ordering.
        self.strengths = tuple(p**(6//len(c)) for p,c in zip(self.products,CYCLES,strict=True))
        self.strongest = max(self.strengths)
        self.cycle = CYCLES[self.strengths.index(self.strongest)]

    def decision(self, delta):
        r = factor(delta)
        if max(self.products[:3]) > r**2:
            return 'pair'
        if max(self.products[3:]) > r**3:
            return 'triangle'
        return 'fits'

    def check(self, delta):
        status = self.decision(delta)
        solution = witness(self.rows, delta)
        assert (solution is not None) == (status == 'fits')
        if solution is None:
            actual = Q(1)
            for j,k in edges(self.cycle):
                y = self.rows[self.source[j,k]]
                actual *= y[j]/y[k]
            assert actual > factor(delta)**len(self.cycle)
        return status

    def bracket(self):
        """First feasible millionth, including zero. One is an open upper limit."""
        if self.check(0) == 'fits':
            return 0,0
        left, right = 0, SCALE
        while right-left > 1:
            mid = (left+right)//2
            if self.decision(Q(mid,SCALE)) == 'fits':
                right = mid
            else:
                left = mid
        assert self.check(Q(left,SCALE)) != 'fits'
        if right < SCALE:
            assert self.check(Q(right,SCALE)) == 'fits'
        return left, right
