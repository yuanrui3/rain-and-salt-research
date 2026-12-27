"""Check inclusion and the fine-reference probes on fabricated pair IDs."""
import numpy as np
from study import select


def run():
    e = np.zeros((1024,5,11))
    e[:,:,2] = 480
    e[::2,1,8] = .3
    e[1::2,2,8] = .3
    # Interleave excluded pairs and permute sizes. Never pass the final event.
    e[:,4] = np.nan
    z = np.column_stack((-np.repeat(np.arange(512),2),np.zeros(1024)))
    ids = np.arange(1,329,2)
    durations = sum(([minutes]*n for minutes,n in
                     [(56,25),(40,43),(24,38),(48,25),(32,33)]),[])
    for i,d in zip(ids,durations,strict=True):
        e[2*i:2*i+2,3,2] = 60*d
    x,b,probes = select(z,e)
    assert b.shape==(328,4,11) and np.isfinite(b).all()
    np.testing.assert_array_equal(x[:,0],-np.repeat(ids,2))
    expected = []
    for minutes in (24,32,40,48,56):
        matches = [j for j,d in enumerate(durations) if d==minutes]
        for j in (min(matches),max(matches)):
            expected += [2*j,2*j+1]
    assert probes == expected
    try:
        select(z,e[:-2])
    except ValueError:
        pass
    else:
        raise AssertionError('shape')
    for key,value in [((2,3,2),480),((slice(2,4),3,2),480),((2,1,8),0)]:
        bad = e.copy()
        bad[key] = value
        try:
            select(z,bad)
        except (AssertionError,ValueError):
            continue
        raise AssertionError('bad pair')
    print('PASS invented duration filter, twenty probes, exclusions and four faults')


if __name__=='__main__':
    run()
