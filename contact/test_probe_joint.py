"""Eight-bit audit by listing all reachable measurements."""
from itertools import product
from pathlib import Path
import numpy as np
from probe_joint import attributes,codes,scores,regions,PAIRS


def sets(q,ids,r):
    out = []
    for col in range(17):
        possible = set()
        for k in ids:
            ranges = [range(max(0,x-r),min(255,x+r)+1) for x in q[k,col]]
            possible.update(product(*ranges))
        out.append(possible)
    return [not out[i].isdisjoint(out[j]) for i,j in PAIRS]


def main():
    base = Path(__file__).parent
    summary = {}
    for line in (base/'probe-noise.txt').read_text().splitlines():
        row = line.split()
        if row[1]=='8':
            summary[row[0],row[2],int(row[3])] = tuple(map(int,row[4:]))
    assert len(summary)==18
    for mode in ('neural','reference','base'):
        q = codes(tuple(attributes(mode))[1],8)
        for name,groups in regions().items():
            d = scores(q,groups)
            for r in (0,1):
                for k,channels in enumerate((1,3)):
                    actual = np.array([sets(q[:,:,:channels],ids,r) for ids in groups])
                    np.testing.assert_array_equal(actual,d[:,:,k]<=2*r)
                    if k==0:
                        assert summary[mode,name,r]==((~actual.any(axis=1)).sum(),len(groups),actual.sum())
    print('PASS all scalar and joint eight-bit masks and archived scalar counts')


if __name__=='__main__':
    main()
