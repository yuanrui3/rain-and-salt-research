"""Exact margins for bounded changes of both computed roughness values."""
from fractions import Fraction as F
from pathlib import Path
from patch_certificate import sources,save,T
E=F(1,10**10)


def margins(x,y,m):
    cx=save(x,m)[0]
    center,l,u=save(y,m)
    near=max(0,l-x,x-u)
    far=max(u-x,x-l)
    half=F(1,2*m)
    # Per-component slack. Both terms may vary in the source test.
    return (abs(abs(x-y)-T)/2,half-abs(x-cx),half-abs(y-center),
            abs(abs(x-center)-T),abs(near-T),abs(far-T))


def run(fields):
    ref,net,table=fields
    for name,values in [('Network',net),('Lookup',table)]:
        for m in (255,65535):
            rows=[margins(F(float(x)),F(float(y)),m) for x,y in zip(ref,values)]
            cols=list(zip(*rows))
            yield name,m,tuple(min(c) for c in cols),tuple(sum(z<=E for z in c) for c in cols)


if __name__=='__main__':
    for name,m,mins,counts in run(sources(Path(__file__).resolve().parents[1])):
        print(name,m,*('%.8g'%v for v in mins),counts)
