"""Recompute by scalar storage and schedule increments, including closed sites."""
from pathlib import Path
from math import fsum,hypot,sqrt
from struct import pack,unpack
from collections import Counter
from itertools import product
import numpy as np
from drift_order_pairs import HERE,calculations,get_fields


def independent(x,bits,channel):
    n = len(x)
    y = x[...,3:] if channel=='rough' else x[...,:3]
    fmt = {16:'>e',32:'>f',64:'>d'}[bits]
    decoded = np.array([unpack(fmt,pack(fmt,a))[0] for a in y.ravel()]).reshape(y.shape)
    if channel=='unit':
        flat = decoded.reshape(-1,3)
        decoded = np.array([row/hypot(*row) for row in flat]).reshape(y.shape)
    distances,limits = [],[]
    for i in range(n):
        wet0,dry0,wet1,dry1 = decoded[i]
        shift = (wet1-wet0)-(dry1-dry0)
        distances.append(hypot(*shift.ravel())/4)
        limits.append(fsum(hypot(*e.ravel())/4 for e in decoded[i]-y[i]))
    return distances,limits


def label(d):
    return 'H' if d>1e-9 else 'L' if d< -1e-9 else 'T'


def check():
    fields,support = get_fields()
    assert Counter(support)=={2:84,1:17,0:63}
    report = (HERE/'drift-order-pairs.txt').read_text().splitlines()
    assert report[0]=='pairs 164 sites 16 active_both 84 active_one 17 inactive 63'
    originals = {}
    for line,item in zip(report[2:],calculations(fields,support),strict=True):
        bits,c,pairs,pooled,limits,safe,counts,changed = item
        source = 'normal' if c=='unit' else c
        one,two = [independent(x,bits,c) for x in fields]
        values = one[0],two[0]
        gap = [b-a for a,b in zip(*values,strict=True)]
        if bits==64:
            originals[c] = gap
        original = originals[source]
        for a,b in zip(pairs,values,strict=True):
            assert max(abs(x-y) for x,y in zip(a,b,strict=True))<1e-10
            assert all(v==0. for v,k in zip(b,support,strict=True) if k==0)
        np.testing.assert_allclose(limits,[one[1],two[1]],atol=1e-12,rtol=0)
        expected = [sqrt(fsum(v*v for v in row)/164) for row in values]
        np.testing.assert_allclose(pooled,expected,atol=1e-10,rtol=0)
        classes = Counter()
        for j,(d,y) in enumerate(zip(original,gap,strict=True)):
            classes[label(d),label(y)] += 1
            assert label(y)==label(pairs[1,j]-pairs[0,j])
            certified = abs(abs(d)-1e-9)>one[1][j]+two[1][j]+1e-15
            assert certified==safe[j]
            if certified:
                assert label(d)==label(y)
        row = line.split()
        assert row[:3]==[str(bits),c,'164']
        np.testing.assert_allclose(list(map(float,row[3:6])),[*expected,expected[1]-expected[0]],
                                   atol=1e-15,rtol=0)
        assert int(row[6])==changed==0 and int(row[7])==safe.sum()
        assert list(map(int,row[8:]))==[classes[k] for k in product('LTH',repeat=2)]==list(counts)
        assert label(expected[1]-expected[0])==label(float(row[5]))=='H'
    fixed = [np.broadcast_to(np.array([0.,0.,1.,.09]),(164,4,16,4))]*2
    for _,_,x,s,_,_,cnt,_ in calculations(fixed,support):
        assert np.all(x==0) and np.all(s==0) and cnt[4]==164


if __name__=='__main__':
    check()
