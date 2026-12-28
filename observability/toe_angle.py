"""Sensitivity of the fixed-pose separations to a symmetric rotation."""
from fractions import Fraction as F
from pathlib import Path
from math import atan, degrees
from itertools import product

from opposed import DEPTH, FOCAL, PAIR, SITES, image
from test_opposed import feasible

HERE = Path(__file__).resolve().parent


def required(D,s,c,e,H):
    # View with j*q <= 0 cannot exceed the aligned target at h=H
    # before rotation, after flipping its sensor coordinate by j.
    v = s*DEPTH/(D+c*DEPTH)-2*e/FOCAL
    a = s*H/(D+c*H)
    assert 0<=a<v<1
    return (v-a)/(1+a*v)


def succeeds(D,s,c,e,H,t,d=DEPTH):
    assert abs(t)<=F(1,1000)
    ok = True
    for j,x in product(PAIR,SITES):
        u = image(D,s,c,j,x,0,H)
        v = (u+j*t*FOCAL)/(1-j*t*u/FOCAL)
        assert abs(v)<FOCAL
        target = image(D,s,c,j,x,0,d if x==0 else 0)
        reading = (target+v)/2
        ok &= abs(reading-target)<=e and abs(reading-v)<=e
    return ok


def main():
    print('D_mm sine e_px H_mm lower_tangent arcsec_per_camera status')
    count = 0
    for row in (HERE/'opposed.txt').read_text().splitlines()[1:]:
        D,s,e,H,one,repeat,independent,shared,_ = row.split()
        if independent!='1' or shared!='0':
            continue
        count += 1
        D,s,e,H = int(D),F(s),F(e),F(H)
        c = {F(3,5):F(4,5),F(4,5):F(3,5)}[s]
        t = required(D,s,c,e,H)
        assert succeeds(D,s,c,e,0,F(0),F(0))
        assert not feasible(D,s,c,e,H,PAIR)
        assert 0<t-F(1,10**12)<t<=F(1,1000)
        assert not feasible(D,s,c,e,H,PAIR,t-F(1,10**12))
        status = 'unresolved'
        if succeeds(D,s,c,e,H,t):
            assert feasible(D,s,c,e,H,PAIR,t)
            status = 'attained'
        print(D,s,e,H,t,f'{degrees(atan(float(t)))*3600:.6f}',status)
    assert count==10


if __name__=='__main__':
    main()
