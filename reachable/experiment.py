"""One frozen weather pair. Verify exact and numerical schedules independently."""
from fractions import Fraction as F
from math import exp
import numpy as np

from surface import checked, rms, surface
from test_identity import advance_heat, geometric, identity, smooth, frost
import cell

ORDERS = ('WD','DW')
SPLITS = (8,16,24)
TOTAL = F(32,60)
INIT = F(2,25)
# Each row is the heat numerator, sum of transfer and mixing coefficients
# (both in hundredths), deposit and inverse relaxation time per hour.
RATES = {name:(F(a,8500),F(b*144,418600),d,k)
         for name,a,b,d,k in [('W',-637,1363,F(0),F(57,100)),
                              ('D',-1943,1157,F(0),F(23,100)),
                              ('C',-5243,1157,F(4,5),F(23,100))]}


def events(names,minutes):
    return np.array([[0,.5,60*minutes,{'W':1,'D':0,'C':-3}[n],1,0,0,0,
                      int(n=='W'),80,0] for n in names],float)


def close(a,b):
    np.testing.assert_allclose(a,np.asarray(b,float),rtol=0,atol=1.e-12)


def prefix(seconds):
    h = [INIT,INIT]
    z = np.array([[.08,0.],[.08,0.]])
    dt = F(seconds,3600)
    n = 96*60//seconds
    assert n*dt==F(8,5)
    for names in zip(*ORDERS):
        z = cell.advance(z,events(names,96),seconds)
        for i,name in enumerate(names):
            a,b,d,_ = RATES[name]
            assert d==0
            stepped = advance_heat(h[i],a,b,dt,n)
            assert stepped==geometric(h[i],a,b,dt,n)
            h[i] = stepped
        close(z,[(value,0) for value in h])
    assert max(h)<0 and np.all(z[:,1]==0)
    return h,z


def continuous_split(z,split):
    for m in (split,32-split):
        z = cell.advance(z,events('CC',m),0)
    return z


def code(x):
    return (x*255+F(1,2))//1


def schedule(h,z,split):
    a,_,d,k = RATES['C']
    heat = list(h)
    r = F(0)
    direct = z
    for minutes in (split,32-split):
        t = F(minutes,60)
        assert 0<k*t<1
        heat = [x+a*t for x in heat]
        assert max(heat)<0
        r += (d-r)*k*t
        direct = cell.advance(direct,events('CC',minutes),60*minutes)
        close(direct,[(x,r) for x in heat])
    result = []
    for x in heat:
        assert 0 < -x < F(8,5)
        raw = frost(-x,r)
        result.append((x,r,raw,code(raw)))
    np.testing.assert_array_equal(surface.packed(direct)[:,2],[row[3] for row in result])
    close(.85*direct[:,1]*surface.smooth(-direct[:,0]/1.6),[row[2] for row in result])
    return result


def contrast(rows,col):
    return rows[0][col]-rows[1][col]


def number(x):
    return f'{float(x):.15f}'


def report_states(label,split,rows):
    for history,(heat,rime,raw,byte) in zip(ORDERS,rows):
        print('state',label,split,history,number(heat),number(rime),number(raw),byte)


def finite(seconds):
    h,z = prefix(seconds)
    print('entry',seconds,*map(number,h),'rime 0 0')
    rows = [schedule(h,z,m) for m in SPLITS]
    for m,current in zip(SPLITS,rows):
        report_states(seconds,m,current)
    p,q = [-entry[0] for entry in rows[0]]
    s1,s2 = smooth(p*F(5,8)),smooth(q*F(5,8))
    print('ramp',seconds,number(s1),number(s2),number(s1-s2))
    _,_,d,k = RATES['C']
    for i in (1,2):
        m = SPLITS[i]
        shift,expected = identity(p,q,F(0),d,k,TOTAL,F(8,60),F(m,60))
        assert all(rows[i][j][1]-rows[0][j][1]==shift for j in range(2))
        delta = [contrast(rows[i],c)-contrast(rows[0],c) for c in range(4)]
        assert delta[:3]==[0,0,expected]
        if m==24:
            assert rows[i]==rows[0]
        else:
            primary = expected
        print('rime_shift',seconds,m,str(shift),number(shift))
        print('drift',seconds,m,*map(number,delta[:3]),delta[3],number(F(delta[3],255)))
    return primary,rows,z


def continuous(here):
    # The incoming states are identical to the ten-second experiment.
    a,_,d,k = map(float,RATES['C'])
    expected = here.copy()
    expected[:,0] += a*float(TOTAL)
    expected[:,1] = d*(1-exp(-k*float(TOTAL)))
    rows = []
    for split in SPLITS:
        z = continuous_split(here,split)
        close(z,expected)
        raw = .85*z[:,1]*surface.smooth(-z[:,0]/1.6)
        byte = surface.packed(z)[:,2].astype(int)
        np.testing.assert_array_equal(byte,np.floor(255*raw+.5))
        rows.append([(*state,x,int(c)) for state,x,c in zip(z,raw,byte)])
        report_states('continuous',split,rows[-1])
    for m,current in zip(SPLITS[1:],rows[1:]):
        delta = [contrast(current,c)-contrast(rows[0],c) for c in range(4)]
        close(delta[:3],[0,0,0])
        print('drift continuous',m,*map(number,delta[:3]),delta[3],number(F(delta[3],255)))


def material(rows,z):
    ref = cell.advance(z,events('CC',32),10)
    mask = surface.smooth((surface.packed(ref)[:,0]/255.-.04)/.90)
    # Coverage only depends on heat, which changes linearly while frozen.
    exact_mask = [smooth((F(code(smooth(-x*F(4,5))),255)-F(1,25))/F(9,10))
                  for x,_,_,_ in rows[0]]
    close(mask,exact_mask)
    print('gate',*map(number,mask))
    print('material input gate model split roughness_rms normal_rms')
    for name,index,scale in [('raw',2,1),('byte',3,255)]:
        signal = np.array([[float(row[index])/scale for row in branch] for branch in rows])
        for tag,gate in [('reference',mask),('open',np.ones(2))]:
            for mode in ('reference','neural'):
                fields = checked(signal,gate,mode)
                for i in (1,2):
                    r,n = rms(fields,i)
                    if i==2:
                        close([r,n],[0,0])
                    print('material',name,tag,mode,SPLITS[i],number(r),number(n))


def main():
    for name,rates in RATES.items():
        close(np.array(cell.rates(events(name,32)))[:,0],rates)
        print('rates',name,*rates)
    print('state prefix_seconds split order signed_heat rime raw_frost byte')
    print('drift prefix_seconds split signed_heat rime raw_frost codes packed_frost')
    x,rows,z = finite(10)
    y,_,_ = finite(2)
    print('primary_nonzero',x!=0,'same_sign',((x>0)-(x<0))==((y>0)-(y<0)))
    continuous(z)
    material(rows,z)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
