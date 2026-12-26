"""Certified comparisons for a right-closed trace and left-closed heat bins."""
from bisect import bisect_left,bisect_right
from fractions import Fraction as Q


def exponential(z,n):
    z = Q(z)
    if not 0<=z<=1 or type(n)!=int or n<1:
        raise ValueError('Expected a unit argument and positive degree')
    total = term = Q(1)
    for k in range(1,n+1):
        term *= z/k
        total += term
    return total,total+term*z/(n+1)*Q(n+2,n+1)


def orders(brackets,levels):
    # Multiples of 1/(2 levels) are precisely endpoints, edges and centers.
    previous = Q(0)
    cells = []
    for low,high in brackets:
        if not previous<low<=high<1:
            raise ArithmeticError('Cut order uncertain')
        i = int(low*(2*levels))
        if not i<low*(2*levels)<=high*(2*levels)<i+1:
            raise ArithmeticError('Edge or center not separated')
        cells.append(i)
        previous = high
    return cells


def classify(h,cuts,edges):
    return bisect_left(cuts,h),bisect_right(edges,h)


def histogram(values,bounds):
    if len(values)+1!=len(bounds) or bounds[0]!=0 or bounds[-1]!=1:
        raise ValueError('Incomplete domain')
    lengths = {}
    for i,k in enumerate(values):
        width = bounds[i+1]-bounds[i]
        if width<=0 or k<0:
            raise ValueError('Invalid width or count')
        lengths[k] = lengths.get(k,0)+width
    return lengths
