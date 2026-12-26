"""Exact interval lookup for a display-only save on the uint32 grid."""
from bisect import bisect_left
from fractions import Fraction
from struct import iter_unpack, pack

M = 2**32-1
CAP = 45247


def validate(points):
    if len(points)>=CAP or any(type(q) is not int or not 0<q<M for q in points):
        raise ValueError('Invalid table size or split')
    if any(q>=r for q,r in zip(points,points[1:])):
        raise ValueError('Splits out of order')


def encode(points):
    validate(points)
    return b''.join(pack('<I',q) for q in points)


def decode(raw):
    if len(raw)%4:
        raise ValueError('Partial boundary')
    points = tuple(q for q, in iter_unpack('<I',raw))
    validate(points)
    return points


def save(points,heat):
    if not isinstance(heat,Fraction) or not 0<=heat<=1:
        raise ValueError('Exact rational heat required')
    return pack('<H',bisect_left(points,heat*M))


def restore(points,record):
    if len(record)!=2:
        raise ValueError('Expected a two-byte liquid record')
    i = int.from_bytes(record,'little')
    if i>len(points):
        raise ValueError('Unknown record')
    return (Fraction(points[i-1] if i else 0,M),
            Fraction(points[i] if i<len(points) else M,M))
