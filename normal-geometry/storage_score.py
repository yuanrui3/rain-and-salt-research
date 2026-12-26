"""Paired schedule drift with fixed per-site two-byte normal encodings."""
from fractions import Fraction
from math import sqrt
from pathlib import Path
import sys
import numpy as np
from storage import delta, losses, ranking

sys.path.append(str(Path(__file__).resolve().parents[1]/'contact'))
from offset_light import energy, lamps, margin
from offset_slope import encode_pair

TOL = 1e-12


def encode(v,fmt):
    if fmt=='S':
        return encode_pair(v,8)
    scale = {'X':508,'U':127}[fmt]
    def code(x):
        u = int(abs(Fraction(float(x)))*scale+Fraction(1,2))
        assert 0<=u<=127
        return 127-u if x<0 else 127+u
    return 256*code(v[0])+code(v[1])


def independent(v,fmt):
    scale = 127 if fmt=='U' else 508
    a,b = float(v[2]).as_integer_ratio() if fmt=='S' else (1,1)
    signed = []
    for value in v[:2]:
        p,q = float(value).as_integer_ratio()
        k = (2*scale*abs(p)*b+q*a)//(2*q*a)
        signed.append(-k if p<0 else k)
    x,y = signed
    if fmt=='S':
        z = scale
        length = sqrt(x*x+y*y+z*z)
    else:
        z = sqrt(scale*scale-x*x-y*y)
        length = scale
    return ((127+x)<<8)|(127+y),(x/length,y/length,z/length)


def decode(n,fmt):
    assert fmt in ('S','X','U')
    assert np.all(n[...,2]>0) and np.max(abs(n[...,:2]/n[...,2:]))<=.21+TOL
    raw = n.reshape(-1,3)
    words = np.array([encode(v,fmt) for v in raw],dtype=np.int64)
    x,y = np.divmod(words,256)
    assert np.all((words>=0)&(x<255)&(y<255))
    xy = (np.column_stack((x,y))-127)/(127 if fmt=='U' else 508)
    if fmt=='S':
        q = np.column_stack((xy,np.ones(len(xy))))
        q /= np.linalg.norm(q,axis=1,keepdims=True)
    else:
        q = np.column_stack((xy,np.sqrt(1-np.sum(xy**2,axis=1))))
    check,other = zip(*(independent(v,fmt) for v in raw))
    np.testing.assert_array_equal(words,check)
    np.testing.assert_allclose(q,other,rtol=0,atol=TOL)
    return words.reshape(n.shape[:-1]),q.reshape(n.shape)


def direct(n,lamp):
    v = np.maximum(n@lamp,0)
    return (v[:,0]-v[:,2])-(v[:,1]-v[:,3])


def measure(n,q):
    margin(n)
    margin(q)
    d,s = delta(n),delta(q)
    for v in (n,q):
        np.testing.assert_array_equal(delta(v[:,[2,3,0,1]]),-delta(v))
    vec = np.stack((d,s,s-d))
    predicted = energy(vec)
    checks = []
    for lamp in lamps():
        a,b = direct(n,lamp),direct(q,lamp)
        sample = np.stack((a,b,b-a))
        np.testing.assert_allclose(sample,vec@lamp,atol=TOL,rtol=0)
        checks.append(sample**2)
    observed = np.mean(checks,axis=0)
    np.testing.assert_allclose(observed,predicted,atol=TOL,rtol=0)
    rms = np.sqrt(np.mean(predicted,axis=(1,2)))
    np.testing.assert_allclose(rms,np.sqrt(np.mean(observed,axis=(1,2))),atol=TOL,rtol=0)
    return (*rms,*losses(d,s))


def collect():
    from score import observations
    rows,words = {},{}
    for arm,frost,a,b in observations():
        for name,v in [('First',a),('Second',b)]:
            assert v.shape==(164,4,16,3) and v.dtype==np.float64
            margin(v)
            unit = v/np.linalg.norm(v,axis=-1,keepdims=True)
            for fmt in 'SXU':
                key = (frost,fmt,arm)
                codes,q = decode(v,fmt)
                words.setdefault(key,[]).append(codes)
                for group in ('all','omit30'):
                    ids = np.arange(164)
                    if group=='omit30':
                        ids = ids[ids!=30]
                    rows[name,group,frost,fmt,arm] = measure(unit[ids],q[ids])
    assert len(rows)==48 and len(words)==12
    return rows,{k:int(np.count_nonzero(a!=b)) for k,(a,b) in words.items()}


def decision(low,high):
    orig,stored = high[0]-low[0],high[1]-low[1]
    return (orig,stored),(ranking(orig),ranking(stored),low[0]-low[2]>TOL,high[0]-high[2]>TOL)


def report(rows,words):
    def line(*fields):
        print('| '+' | '.join(map(str,fields))+' |')
    def micro(values):
        return [f'{1e6*v:.6f}' for v in values]
    print('# Two-byte normals and weather-order drift\n')
    print('The [protocol](StoragePlan.md) uses S for bounded slopes, X for bounded transverse '
          'components and U for full-range components. RMS and signed gaps are in millionths '
          'of unit diffuse response. Lost and added counts use the vector threshold. '
          'The last two decision columns require error below signal in each arm.\n')
    decisions = {}
    for name in ('First','Second'):
        print(f'## {name} reconstruction\n')
        print('| Pairs | Frost | Format | Weight | Original | Stored | Error | Lost | Added | Pair-sites |')
        print('|---|---|---|---|---:|---:|---:|---:|---:|---:|')
        for (ev,group,frost,fmt,arm),v in rows.items():
            if ev==name:
                line(group,frost,fmt,arm,*micro(v[:3]),*v[3:])
        print('\n| Pairs | Frost | Format | Original gap | Stored gap | Original | Stored | main | both |')
        print('|---|---|---|---:|---:|---|---|---|---|')
        for group in ('all','omit30'):
            for frost in ('byte','continuous'):
                for fmt in 'SXU':
                    key = name,group,frost,fmt
                    gaps,flags = decision(rows[key+('main',)],rows[key+('both',)])
                    decisions[key] = flags
                    line(group,frost,fmt,*micro(gaps),*flags[:2],*('yes' if f else 'no' for f in flags[2:]))
        ok = decisions[name,'all','byte','S']==('increase','increase',True,True)
        print(f'\nThis reconstruction {"met" if ok else "missed"} the joint criterion.\n')
    changes = sum(v!=decisions['Second',g,f,k] for (name,g,f,k),v in decisions.items() if name=='First')
    print(f'Decision sets differed in {changes} of 12 comparisons. The first reconstruction is primary.\n')
    print('| Frost | Format | Weight | Word differences | Words |')
    print('|---|---|---|---:|---:|')
    for key,value in words.items():
        line(*key,value,164*4*16)
    print('\nThese synthetic comparisons assess drift retention only. Run `python normal-geometry/storage_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
