"""Rotate both endpoints and test fixed allocations from PairRotationPlan.md."""
import numpy as np
from pair_storage import PAIRED, slope, restore, metrics
from score import observations


def rotation(angle):
    a = np.deg2rad(angle)
    c,s = np.cos(a),np.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])


def settings():
    for scale,center,endpoint in [(.075,10,14),(.125,10,15),(1,13,18)]:
        for name in (*PAIRED,'xy','slope'):
            b,c = (center,13) if name in PAIRED else (endpoint,endpoint)
            yield name,b,c,scale


def ranges(field,name,limit):
    assert field[...,2].min()>0
    u,v = field[:,::2],field[:,1::2]
    def coord(x):
        return slope(x) if name.startswith('slope') else x[...,:2]
    if name in PAIRED:
        size = abs(coord((u+v)/2)).max(axis=-1)
        chord = abs((u-v)[...,:2]).max(axis=-1)
    else:
        size = np.maximum(abs(coord(u)),abs(coord(v))).max(axis=-1)
        chord = np.zeros_like(size)
    assert size.size == 5248
    return size.max(),chord.max(),((size>limit)|(chord>1/32)).sum()


def main():
    fields = list(observations())
    print('scale method angle arm frost largest chord overflow max_angle relative pass changed control')
    for name,b,c,scale in settings():
        for angle in (0,5,15,30,40):
            r = rotation(angle)
            passes = controls = 0
            for arm,frost,field,_ in fields:
                x = field @ r.T
                largest,h,bad = ranges(x,name,scale)
                if bad:
                    try:
                        restore(x,name,b,c,scale)
                    except ValueError:
                        result = '- - 0'
                    else:
                        raise AssertionError('overflow accepted')
                else:
                    a,_,e = metrics(x,restore(x,name,b,c,scale))
                    ok = a<=.01 and e<=.1
                    passes += int(ok)
                    result = f'{a:.10f} {e:.10f} {int(ok)}'
                base = restore(field,name,b,c,scale)
                local = restore(x @ r,name,b,c,scale)
                changed = (local!=base).any(axis=-1).sum()
                errors = np.subtract(metrics(x,local @ r.T),metrics(field,base))
                control = abs(errors).max()<=1e-10
                controls += int(control)
                print(scale,name,angle,arm,frost,f'{largest:.9f}',f'{h:.9f}',bad,
                      result,changed,int(control))
            print('summary',scale,name,angle,passes,controls)


if __name__=='__main__':
    main()
