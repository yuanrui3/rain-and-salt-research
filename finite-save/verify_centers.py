"""Check every distinct reconstructed heat against a direct byte replay."""
import numpy as np
from segments import index


def verify(initial,groups,intervals,heats,pack):
    if not heats:
        raise ValueError('Empty reconstruction list')
    find = index(intervals)
    classes = []
    probes = []
    for low,high in heats:
        # A midpoint known only by bounds can still have a certified trace.
        i = find((low,low))
        if find((high,high))!=i:
            raise ArithmeticError('Reconstruction spans a raw cut')
        classes.append(i)
        probes.append((low+high)/2)
    indices = sorted(range(len(heats)),key=classes.__getitem__)
    current = np.array(initial,dtype=np.int32)
    prior = 0
    for start in range(0,len(indices),128):
        block = indices[start:start+128]
        actual = pack([probes[i] for i in block])
        expected = np.empty((len(block),*current.shape),dtype=np.int32)
        for row,i in enumerate(block):
            while prior<classes[i]:
                for k,c,j in groups[prior][2]:
                    assert current[k,c]==j+1
                    current[k,c] = j
                prior += 1
            expected[row] = current
        np.testing.assert_array_equal(expected,actual)
    return classes
