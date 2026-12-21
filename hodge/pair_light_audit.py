"""Recover lighting scores independently from the original material fields."""
from io import BytesIO
from itertools import product
from math import fsum, hypot, sqrt
import numpy as np
from pair_audit import independent, layouts
from pair_reader import pair
from pair_light_decisions import HERE, parse
from pair_light_score import references

LIGHTS = [(theta,0) for theta in (-65,-43,-27,-8,15,25,37,50)]
LIGHTS += [(18,90),(38,-90),(65,47),(43,160)]
NAMES = ('Separate','Coupled','Chart','Linear','Arc')
TESTS = [('Linear','Chart'), ('Arc','Linear'), ('Chart','Separate'), ('Coupled','Separate')]


def illuminate(n,r):
    # Signed polar angles refer to the original overhead view.
    t,a = np.radians(LIGHTS).T
    radial = np.outer(n[...,0],np.cos(a)) + np.outer(n[...,1],np.sin(a))
    vertical = n[...,2].reshape(-1,1)
    def dot(theta):
        return radial*np.sin(theta) + vertical*np.cos(theta)
    l,h = dot(t), dot(t/2)
    power = (2*(1-r*r)/(r*r)).reshape(-1,1)
    values = np.maximum(l,0)*(.3+.5*np.maximum(h,0)**power)
    counts = tuple(int(k) for v in (l,h) for k in ((v<0).sum(),(v==0).sum()))
    return values.reshape(2,17,13,12), counts


def average(image, width):
    # Sum samples over the tensor product stencil. The 5 mm weights are
    # [1,14,1]/16 along either axis.
    if width == 0:
        return image[:,1:-1,1:-1,:]
    if width != 5:
        raise ValueError('unplanned width')
    weights = np.array([1,14,1])
    windows = np.lib.stride_tricks.sliding_window_view(image,(3,3),axis=(1,2))
    return np.einsum('...ij,i,j->...',windows,weights,weights)/256


def rms(x):
    return hypot(*x.flat)/sqrt(x.size)


def check_records(source, clips, data, t, mat):
    normals = source[...,:3]
    roughness = source[...,3]
    target, count = illuminate(normals,roughness)
    assert count == clips[t,mat,'source']
    fields = independent(normals)
    for mode in NAMES:
        raw = layouts(fields[mode],False)['Split']
        assert len(raw)==476
        decoded = pair(BytesIO(raw),mode)
        assert np.all(decoded[...,2]>0)
        predicted, count = illuminate(decoded,roughness)
        assert count == clips[t,mat,mode]
        for w in (0,5):
            ref = average(target[1:]-target[:1],w)[0]
            delta = average(predicted-target,w)
            changed = delta[1]-delta[0]
            for i in range(14):
                k = str(i+1) if i<12 else ('plane' if i==12 else 'outside')
                select = i if i<12 else (slice(0,8) if i==12 else slice(8,12))
                measured = tuple(rms(x[...,select]) for x in (ref,delta,changed))
                np.testing.assert_allclose(measured,data[t,mat,mode,w,k],atol=3e-14,rtol=0)
    return target


def previous(original,clips,t,prior):
    # Before coding, confirm archived probe scores for both fitted materials
    # and the no-change control against the earlier analytic target.
    def lookup(*key):
        matches = [s[len(key):] for s in prior if s[:len(key)]==list(key)]
        assert len(matches)==1
        return matches[0]
    for m in ('analytic','neural','table'):
        label = 'target' if m=='analytic' else m
        recorded = tuple(map(int,lookup('clip',str(t),label)))
        assert recorded==clips[t,m,'source']
    for width,setting in ((0,'point'),(5,'matched')):
        def signal(m):
            a,b = average(original[t,m],width)
            return b-a
        ref = signal('analytic')
        errors = [signal(name)-ref for name in ('neural','table')]+[ref]
        for j in range(12):
            old = list(map(float,lookup('lamp',str(t),setting,str(j+1))[:3]))
            now = [rms(value[...,j])**2 for value in errors]
            np.testing.assert_allclose(old,now,atol=1e-14,rtol=0)


def decisions(data, clips, rows):
    def verdict(t,m,a,b,w,g):
        delta = np.subtract(data[t,m,a,w,g],data[t,m,b,w,g])[1:]
        sign = ['tie' if abs(v)<=1e-12 else ('loss' if v>0 else 'win') for v in delta]
        return sign,delta
    lines = [s.split() for s in rows]
    expected = {(t,m,a,b,w,g) for t,m,(a,b),w,g in product(
        (2,8,12,14,16),('analytic','table','neural'),TESTS,(0,5),('plane','outside'))}
    primary = []
    for s in lines:
        if s[0]!='group' or s[1]=='time':
            continue
        key = (int(s[1]),s[2],s[3],s[4],int(s[5]),s[6])
        expected.remove(key)
        sign, delta = verdict(*key)
        assert sign == s[7:9]
        np.testing.assert_array_equal(delta,list(map(float,s[9:])))
        if key[:4]==(8,'analytic','Linear','Chart'):
            primary.append(sign[1])
    assert not expected and len(primary)==4
    assert lines[0]==['primary','Linear','Chart','pass' if primary.count('win')==4 else 'fail']
    for width in (0,5):
        values = [verdict(8,'analytic','Linear','Chart',width,str(i+1))[0][1] for i in range(12)]
        assert ['lamps',str(width),*[str(values.count(v)) for v in ('win','tie','loss')]] in lines
    for t in (2,14,16):
        control, = [s for s in lines if s[:2]==['control',str(t)]]
        assert list(map(float,control[2:]))==[max(v[i] for k,v in data.items() if k[0]==t) for i in (0,2)]
    assert ['total',*[str(int(fsum(col))) for col in zip(*clips.values())]] in lines
    assert len(lines)==251


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    clips,data = parse((HERE/'pair_light.txt').read_text().splitlines())
    original = {}
    for t,mat,source,_ in references():
        original[t,mat] = check_records(source,clips,data,t,mat)
    archive = [s.split() for s in (HERE.parent/'area-average'/'lit.txt').read_text().splitlines()]
    for t in (2,8,12,14,16):
        previous(original,clips,t,archive)
    decisions(data,clips,(HERE/'pair_light_decisions.txt').read_text().splitlines())
    print('PASS source probes, 75 independent decodes, 2100 scores and 240 group comparisons')
