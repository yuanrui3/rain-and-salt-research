"""Independent input quantization and scalar-table checks for paired replay."""
from decimal import Decimal, localcontext, ROUND_HALF_UP
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from math import sqrt
import numpy as np


def rounded(x,m):
    with localcontext() as ctx:
        ctx.prec = 100
        return int((Decimal.from_float(float(x))*m).to_integral_value(rounding=ROUND_HALF_UP))


def reconstruct(f,g,j,fmt):
    scale = 65535 if fmt=='J16' else 255
    codes = np.array([rounded(x,scale) for x in f.flat]).reshape(f.shape)
    if fmt=='G8':
        gate = np.array([rounded(y,255) for y in g.flat]).reshape(g.shape)/255
    else:
        ratio = np.clip((j/255.-.04)/.90,0.,1.)
        gate = ratio**2*(3-2*ratio)
    return codes/scale,gate


def independently(a,b):
    z = sqrt((1.5+sqrt(.5))/3)
    r = sqrt(1-z*z)
    ring = np.array([[r,0,z],[-r/2,r*sqrt(3)/2,z],[-r/2,-r*sqrt(3)/2,z]])
    def signals(fields):
        normal = np.maximum(0,fields[...,:3]@ring.T)
        return [np.einsum('ijkl,j->ikl',data,[1,-1,-1,1])
                for data in (normal,fields[...,3:])]
    for x,y in zip(signals(a),signals(b),strict=True):
        yield [sqrt(np.mean(t**2))*1e6 for t in (x,y,y-x)]


def audit():
    from score import recover,alt
    with redirect_stdout(StringIO()):
        inputs = recover()
        source = alt.S.packed(alt.study.inputs()[2])[...,0]
    j = np.tile(source,(1,2))
    expected = {}
    for arm,paths in inputs.items():
        for path,(cont,byte,g) in zip(('First','Second'),paths,strict=True):
            for frost,f in [('byte',byte),('continuous',cont)]:
                original = alt.S.material(f,g,'neural')
                for fmt in ('G8','J8','J16'):
                    x,y = reconstruct(f,g,j,fmt)
                    replay = alt.S.material(x,y,'neural')
                    for group,ids in [('all',np.arange(164)),('omit30',np.delete(np.arange(164),30))]:
                        for channel,rms in zip(('normal','roughness'),independently(original[ids],replay[ids]),strict=True):
                            expected[path,group,frost,fmt,channel,arm] = rms
    assert len(expected)==96
    scored,decisions = set(),set()
    for line in Path(__file__).with_name('StateReplayResults.md').read_text().splitlines():
        if line.startswith('## '):
            name = line.split()[1]
        if not line.startswith(('| all |','| omit30 |')):
            continue
        fields = [s.strip() for s in line.split('|')[1:-1]]
        key = (name,*fields[:4])
        if len(fields)==8:
            full = key+(fields[4],)
            np.testing.assert_allclose(list(map(float,fields[5:])),expected[full],rtol=0,atol=5.1e-7)
            scored.add(full)
        else:
            low,high = [expected[key+(arm,)] for arm in ('main','both')]
            gaps = [high[k]-low[k] for k in (0,1)]
            np.testing.assert_allclose(list(map(float,fields[4:6])),gaps,rtol=0,atol=5.1e-7)
            assert fields[6:8]==['tie' if abs(x)<=1e-4 else 'increase' if x>0 else 'decrease' for x in gaps]
            assert fields[8:]==['yes' if a[0]-a[2]>1e-6 else 'no' for a in (low,high)]
            decisions.add(key)
    assert scored==set(expected) and len(decisions)==48
    print('Checked 96 RMS triplets and 48 comparisons by separate input rounding and ring integration.')


if __name__=='__main__':
    audit()
