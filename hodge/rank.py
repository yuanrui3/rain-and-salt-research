"""Sharp paired differences when a reference is stored as marginal tile records."""
import numpy as np

SIDES = (1, 2, 4, 8, 17)
PAIRS = (('Split','Direct'), ('Split','Cosine'), ('Cosine','Direct'))
TOL = 1e-15


def partitions(incoming, side):
    if type(incoming) is not bool or type(side) is not int or side not in SIDES:
        raise ValueError('invalid assignment or tile size')
    # Edge tails for outgoing assignments, edge heads for incoming.
    x,y = np.indices((16,13))
    east = ((x+incoming)//side)*13 + y//side
    x,y = np.indices((17,12))
    north = 221 + (x//side)*13 + (y+incoming)//side
    return np.r_[east.ravel(),north.ravel()]


def status(lo,hi):
    if not np.isfinite((lo,hi)).all() or lo > hi:
        raise ValueError('invalid interval')
    if hi < -TOL:
        return 'lower'
    if lo > TOL:
        return 'higher'
    if lo < -TOL and hi > TOL:
        return 'either'
    return 'tie' if lo >= -TOL and hi <= TOL else 'one_sided'


def bounds(a,b,target,group):
    if (target.ndim != 1 or not target.size or not all(
            v.shape == target.shape and np.isfinite(v).all() for v in (a,b,target,group))):
        raise ValueError('expected equal nonempty finite vectors')
    a,b,target = (np.asarray(v, dtype=float) for v in (a,b,target))
    values = target[np.lexsort((target,group))]

    def place(key):
        # The destination sequence has the same group starts as the reference.
        result = np.empty_like(target)
        result[np.lexsort((key,group))] = values
        return result

    def mse(x,y):
        return np.mean((x-y)**2)

    def difference(ref):
        return mse(a,ref)-mse(b,ref)

    low,high = place(a-b),place(b-a)
    separate = mse(a,place(a))-mse(b,place(b))
    return (difference(target), difference(low), difference(high), separate), (low,high)


def rows():
    from trace import inputs, assign, slopes
    import edge_code as ec
    for time,mat,normal in inputs():
        off,on = map(slopes,normal)
        for incoming in (False,True):
            target = assign(on-off,incoming)
            prediction = {}
            for name in ('Direct','Cosine','Split'):
                code = ec.encode(name,target)
                assert len(code)==214
                prediction[name] = ec.decode(name,code)
            for side in SIDES:
                groups = partitions(incoming,side)
                for a,b in PAIRS:
                    data,_ = bounds(prediction[a],prediction[b],target,groups)
                    actual,lo,hi,separate = data
                    assert lo-1e-18 <= actual <= hi+1e-18
                    assert lo-1e-18 <= separate <= hi+1e-18
                    yield ((time,mat,'in' if incoming else 'out',side,a,b),
                           data, (status(actual,actual), status(lo,hi), status(separate,separate)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print('seconds material edges side first second registered minimum maximum separate order admissible separate_order')
    for key,values,labels in rows():
        print(*key, *(f'{x:.15e}' for x in values), *labels)
