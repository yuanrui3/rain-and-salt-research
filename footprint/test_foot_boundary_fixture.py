"""Sensitivity to the last bit and rejection of damaged archives."""
from math import nextafter
from foot_boundary_fixture import SAVED,checked,decode
from foot_boundary_offset import HERE,D,sweep

assert __debug__

def reject(fn,*args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise AssertionError('Invalid input accepted')

raw=(HERE/'foot-boundary-snapshot.txt').read_bytes()
reject(decode,raw[:-1])
reject(decode,raw[:23]+bytes([raw[23]^1])+raw[24:])

up={int(row[0]):int(row[4])>0 for row in map(str.split,(HERE/'foot-boundary-phase.txt').read_text().splitlines()[1:]) if row[1]=='rough'}
cases=[([tuple(sorted(p)) for p in record],up[i]) for i,record in enumerate(SAVED)]
base=sweep(cases,5)
assert ' '.join(map(str,base))==(HERE/'foot-boundary-offset.txt').read_text().splitlines()[2]
seed,j,k=next((i,h,m) for i,(rows,_) in enumerate(cases) for h,row in enumerate(rows)
              for m,v in enumerate(row) if (-31*v)%D==base[4])
assert (seed,j,k)==(173,30,0)
live=[[x/D for x in p] for p in SAVED[seed]]
col=live[j].index(cases[seed][0][j][k]/D)
x=live[j][col]
live[j][col]=nextafter(x,1.)
assert checked(seed,live)==cases[seed][0]
cases[seed][0][j]=tuple(sorted(int(y*D) for y in live[j]))
after=sweep(cases,5)
assert all(a==b for i,(a,b) in enumerate(zip(base,after,strict=True)) if i!=4)
assert base[3]==200 and base[4]-after[4]==496
live[j][col]=x+2e-12
reject(checked,seed,live)
doc=(HERE/'BoundaryFixture.md').read_text()
assert str(base[4]) in doc and str(after[4]) in doc and '496' in doc
