"""Synthetic integration test with analytic marginal and simultaneous signs."""
import numpy as np

from study import TIMES, PAIRS, joint, reference, report, check
from corners import POINTS


def fixture():
    tables = {}
    rows = ['time channel a b mode bracket base min max']
    x,y = np.meshgrid(np.arange(-8,9), np.arange(-6,7), indexing='ij')
    for t in TIMES:
        tables[t] = {name: np.zeros((2,17,13,4)) for name in ('neural','table','omitted','target')}
        for ch,col,z,plane in [('rough',3,1.3125,-x),('normal',0,1.1875,-y)]:
            if t == 8:
                z,plane = 1.25,-plane
            if t in (8,12):
                tables[t]['target'][1,:,:,col] = z+0.5*plane
                tables[t]['neural'][1,:,:,col] = 1
                tables[t]['table'][1,:,:,col] = 1.5
                # At shift (u,v) the mean target is z ± u/2 or z ± v/2.
                # Signed differences are 1-2*mean, 2.25-3*mean and mean-1.25.
                stats = [(1-2*z,.25),(2.25-3*z,.375),(z-1.25,.125)]
            else:
                stats = [(0.,0.)]*3
            for (a,b),(base,margin) in zip(PAIRS,stats,strict=True):
                center = 'tie' if base == 0 else 'second' if base > 0 else 'first'
                label = 'both_signs' if margin > abs(base) else center
                rows.append(f'{t} {ch} {a} {b} common limit {base:.12e} {base:.12e} {center} '
                            f'{base-margin:.12e} {base+margin:.12e} {label} 0 0 unused')
    return tables, rows


def reject(message, fn, *args):
    try:
        fn(*args)
    except ValueError as e:
        assert str(e) == message, e
    else:
        raise AssertionError('accepted corrupted control')


def test():
    tables,rows = fixture()
    data = reference('\n'.join(rows))
    active = joint(tables,data)
    text = report(active).splitlines()
    assert text[0] == 'origin 00+-'
    # On the x axis there are three possible signs (8 s,12 s), and
    # likewise for y. The transition points are dyadic, giving exact areas.
    xs = {'-+':2,'++':1,'+-':1}
    ys = {'-+':1,'--':1,'+-':2}
    counts = 0
    for row in text:
        cells = row.split()
        if cells[1] != 'both_times':
            continue
        _,_,code,lo,hi,size,tied,unknown,status = cells
        units = xs.get(code[::2],0)*ys.get(code[1::2],0)
        assert int(lo)*16 == int(size)*units and lo == hi
        assert tied == unknown == '0' and status == ('present' if units else 'absent')
        counts += 1
    assert counts == 32
    reject('missing translation bounds',reference,'\n'.join(rows[:-1]))
    reject('duplicate or incomplete controls',reference,'\n'.join(rows+[rows[1]]))
    reject('wrong clock',joint,{},data)
    key = (8,'rough','neural','omitted')
    zero = {p:0 for p in POINTS}
    tied = ['0.000000000000e+00','0.000000000000e+00','tie']*2
    reject('contact advantage no longer strict',check,key,zero,1,tied)
    reject('different marginal bounds',check,key,zero,1,data[key])
    nonzero = {p:1 for p in POINTS}
    positive = ['1.000000000000e+00','1.000000000000e+00','second']*2
    reject('expected tied control',check,(14,*key[1:]),nonzero,1,positive)
    print('PASS synthetic pipeline, origin, all 32 joint rows and six negative controls')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
