"""Return-target and schedule-information controls. No storm replay."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

spec = spec_from_file_location('witness',Path(__file__).with_name('witness.py'))
w = module_from_spec(spec)
spec.loader.exec_module(w)


def number(q):
    return D(q.numerator)/q.denominator


def fixed(h,seconds):
    # Solve the final constant event, holding its starting state fixed.
    # seconds=0 denotes continuous dynamics. No internal state observations.
    c,b,d,k = map(number,w.common())
    start = number(h)
    crossing = (1+b*start/c).ln()
    if seconds:
        dt = D(seconds)/3600
        scale = 1+b*dt
        n = int(crossing/scale.ln())
        assert scale**n < 1+b*start/c < scale**(n+1)
        last_heat = (start+c/b)/scale**n-c/b
        assert 0 < last_heat < c*dt
        stamp = (n+1)*seconds
    else:
        stamp = crossing/b*3600
    out = []
    for m in (24,32):
        assert stamp<m*60
        if seconds:
            assert (m*60)%seconds==0
            frozen_steps = (m*60)//seconds-n
            depth = c*dt*frozen_steps-last_heat
            rime = d*(1-(1-k*dt)**frozen_steps)
        else:
            age = (60*m-stamp)/3600
            depth = c*age
            rime = d*(1-(-k*age).exp())
        out.append(w.packet(Q(depth),Q(rime)))
    return stamp,tuple(out)


def targets():
    _,entries = w.source()
    final = w.witness()[2]
    for seconds in (10,2,0):
        clocks,rows = zip(*(fixed(h,seconds) for h in entries))
        before,after = zip(*rows)
        print(seconds,'first frozen seconds',*(float(t) for t in clocks))
        print('packets',before,after)
        for flag in (0,1):
            compare = (final[flag],after[0],final[2+flag],after[1])
            print(('early','late')[flag],'minus fixed',*map(float,w.contrast_bounds(compare)))


def identify():
    first,before,_ = w.witness()
    histories = {}
    for i,(x,y) in enumerate(((8,16),(16,8))):
        previous=first[i::2]
        assert all(F==0 for C,L,F in previous)
        features = {
            'both packets':before[i::2],
            'elapsed, total, last, count, sorted prefix':(x+y,x+y+8,8,2,tuple(sorted((x,y)))),
            'common entries and coefficients':(w.source()[1],w.common()),
            'ordered lengths':(x,y),'first timestamp':x,'last prefix call':y,
            'earlier packets':previous,'earlier frost':tuple(v[2] for v in previous),
            'earlier coverage':tuple(v[0] for v in previous),
            'earlier uniform depth':tuple(v[1] for v in previous),
        }
        for key,value in features.items():
            histories.setdefault(key,set()).add(value)
    return {key:len(v) for key,v in histories.items()}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with localcontext() as ctx:
        ctx.prec=60
        print(identify())
        targets()
