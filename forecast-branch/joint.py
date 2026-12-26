"""Join certified heat cuts while retaining the changed observation indices."""
from fractions import Fraction
from heapq import merge


def checked(cuts,branch):
    previous = 0
    for lo,hi,indices in cuts:
        if not (isinstance(lo,Fraction) and isinstance(hi,Fraction)):
            raise TypeError('Expected rational bounds')
        if not previous<lo<=hi<1:
            raise ArithmeticError('Unresolved branch ordering or endpoint')
        previous = hi
        keys = frozenset((branch,k) for k in indices)
        if not keys or len(keys)!=len(indices) or any(
                not isinstance(k,int) or not 0<=k<=720 for _,k in keys):
            raise ValueError('Invalid canonical change')
        yield lo,hi,keys


def combine(chains):
    """Return grouped changes and the number of joint cuts with multiple forecasts."""
    path = []
    coincident = 0
    previous = None
    streams = [checked(chain,b) for b,chain in enumerate(chains)]
    for lo,hi,keys in merge(*streams,key=lambda item:item[0]):
        if previous is None or previous[1]<lo:
            path.append(keys)
            previous = lo,hi
            shared = False
        elif previous==(lo,lo) and lo==hi:
            # Two intersecting enclosures alone never establish equality.
            path[-1] = path[-1] | keys
            coincident += int(not shared)
            shared = True
        else:
            raise ArithmeticError('Cannot certify cross-forecast ordering')
    return path,coincident


def project(path,b):
    out = []
    for step in path:
        keys = frozenset(key for key in step if key[0]==b)
        if keys:
            out.append(keys)
    return out
