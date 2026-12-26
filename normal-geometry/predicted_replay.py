"""Check byte admissibility independently of the material evaluator."""
from fractions import Fraction
from joint_bytes import coverage,frost,edges,pack,unpack


def check(j,k):
    if type(j)!=int or type(k)!=int or not 0<=j<=255 or not 0<=k<=255:
        raise ValueError('Expected unsigned bytes')
    expected = k<=frost(edges[j][0],1)
    try:
        rank = pack(j,k)
    except ValueError:
        assert not expected
        return False
    assert expected and unpack(rank)==(j,k)
    return True


def summarize(rows):
    pairs = set()
    invalid,mismatch = [],[]
    for i,(j,k,x,r) in enumerate(rows):
        pairs.add((j,k))
        if not check(j,k):
            invalid.append(i)
        x,r = Fraction(float(x)),Fraction(float(r))
        assert x>=0 and 0<=r<=1
        if (coverage(x),frost(x,r))!=(j,k):
            mismatch.append(i)
    return (len(pairs),len(invalid),invalid[0] if invalid else '-',
            len(mismatch),mismatch[0] if mismatch else '-')


def support_changes(j):
    if j.ndim!=2 or j.shape[1]!=4:
        raise ValueError('Expected two orders in each of two schedules')
    return int((j[:,:2]!=j[:,2:]).sum())
