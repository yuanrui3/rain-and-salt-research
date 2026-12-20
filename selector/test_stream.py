"""Invented samples only. Verify mixed bytes before opening any study phase."""
from struct import pack as scalar
import numpy as np
from stream import pack_selected, read, choose, costs
from storage import pack, reconstruct
from verify import check_records, readers, gather, close, choose_loop, normals


def reject(error, fn, *args):
    try:
        fn(*args)
    except error:
        return
    raise AssertionError('accepted damaged input')


def replace(blob,start,raw):
    return blob[:start]+raw+blob[start+len(raw):]


def run():
    # Asymmetric site, channel and key variation helps expose transposition.
    x = np.random.default_rng(326).uniform(-.15,.15,(16,128,128,3))
    x[...,2] += .5
    x[0] = (0.,0.,.09)
    direct,basis = (pack(x,k) for k in ('anchored','offset'))
    a,b = readers(direct,basis)
    for ref,src,k in [(a,direct,'anchored'),(b,basis,'offset')]:
        close(ref,reconstruct(src,k,128,128))
    assert not np.array_equal(a,b)
    zero = np.zeros((32,32),dtype=bool)
    checker = (np.indices((32,32)).sum(axis=0)%2).astype(bool)
    cases = [zero,~zero,checker,~checker]
    for index in (0,7,8,31,32,321,511,512,1023):
        mask = zero.copy()
        mask.flat[index] = True
        cases.append(mask)
    for mask in cases:
        blob = pack_selected(direct,basis,mask)
        check_records(blob,direct,basis,mask)
        close(read(blob),gather(a,b,mask))
    reject(ValueError,read,blob[:-1])
    reject(ValueError,read,blob+b'x')
    for pos,code in [(0,scalar('<f',20)),(72,scalar('<f',np.nan)),
                     (140,scalar('<f',np.inf)),(144,scalar('<e',np.nan)),
                     (238,scalar('<e',np.inf))]:
        reject(ValueError,read,replace(blob,pos,code))
    reject(ValueError,pack_selected,direct,basis,mask.astype(int))
    reject(ValueError,pack_selected,direct,basis,mask.ravel())
    reject(ValueError,pack_selected,direct[:-1],basis,mask)
    reject(ValueError,pack_selected,direct,basis+b'x',mask)
    reject(ValueError,pack_selected,direct[:-1]+b'x',basis,mask)
    for pos in (0,144,240,367,368,384,401,74095):
        altered = replace(blob,pos,bytes([blob[pos]^1]))
        reject(AssertionError,check_records,altered,direct,basis,mask)
    # A direct target makes the direct stream exact, and likewise for the basis.
    for target,expected in [(normals(a[::2]),False),(normals(b[::2]),True),
                            (normals(x),None)]:
        actual = choose(direct,basis,target)
        np.testing.assert_array_equal(actual,choose_loop(a,b,target))
        if expected is not None:
            assert (actual==expected).all()
    reject(ValueError,costs,direct,'anchored',a)
    clear = np.zeros_like(x)
    clear[...,2] = .09
    same = choose(pack(clear,'anchored'),pack(clear,'offset'),normals(clear))
    assert not same.any()
    print('PASS 13 masks, all records and 31 levels, corruptions, controls and ties')


if __name__=='__main__':
    run()
