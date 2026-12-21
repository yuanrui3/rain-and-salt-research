"""Independent flags, scalar response decisions and cross-term checks."""
from math import dist, fsum, hypot, isclose, sqrt
from pathlib import Path
import numpy as np
from visit_stream import encode
from visit_verify import unpack
import pole_mask

HERE = Path(__file__).resolve().parent
K = (0.,0.,1.)
TOL = 1e-12
GROUPS = ('neither','omission','stamp','both')
TIMES = {'Early':(2,3,8,14),'Late':(2,7,8,14)}


def bit(v):
    x,y,z = v
    return int(x==0 and y==0 and z==1)


def history(source,mode):
    raw,_ = encode(source,mode)
    length,images,ties = unpack(source,mode)
    assert not ties and length==len(raw) and np.all(images[:,:,2]>0)
    flags = bytearray()
    for field in source:
        integer = sum(bit(v)<<j for j,v in enumerate(field))
        flags.extend(integer.to_bytes(28,'little'))
    combined = pole_mask.write(source,mode)
    assert raw+bytes(flags)==combined
    corrected = np.array([[K if bit(x) else v for x,v in zip(orig,frame,strict=True)]
                          for orig,frame in zip(source,images,strict=True)])
    for apply,values in ((False,images),(True,corrected)):
        np.testing.assert_allclose(pole_mask.decode(combined,apply),values,
                                   atol=2e-14,rtol=0)
    return length,len(combined),images


def scalar(source,a,b):
    # Reconstruct the corrected endpoint errors locally without the display code.
    groups = {k:[0,0,0,0,0,[]] for k in GROUPS}
    records = []
    witnesses = []
    for j,(x,y,u,v) in enumerate(zip(*source,a,b,strict=True)):
        left,right = bit(x),bit(y)
        group = groups[GROUPS[left+2*right]]
        e,f = u-x,v-y
        ee,ff = dist(u,x)**2,dist(v,y)**2
        cross = fsum(float(p)*float(q) for p,q in zip(e,f,strict=True))
        pre = hypot(*((v-u)-(y-x)))
        if left and right:
            delta = -(pre**2)
        elif left:
            delta = 2*cross-ee
        elif right:
            delta = 2*cross-ff
        else:
            delta = 0.
        post = hypot(*(((y if right else v)-(x if left else u))-(y-x)))
        assert abs(post**2-pre**2-delta)<2e-15
        before = (ee+ff)/2
        after = ((1-left)*ee+(1-right)*ff)/2
        group[0] += 1
        group[1 if pre-post>TOL else 3 if post-pre>TOL else 2] += 1
        if left!=right and post-pre>TOL and sqrt(before)-sqrt(after)>TOL:
            group[4] += 1
            witnesses.append(j)
        group[5].append(delta)
        records.append((before,after,pre**2,post**2))
    assert len(records)==221
    means = [fsum(values)/221 for values in zip(*records,strict=True)]
    parts = {name:(g[:5],fsum(g[5])/221) for name,g in groups.items()}
    assert abs(fsum(v[1] for v in parts.values())-(means[3]-means[2]))<2e-15
    count = groups['stamp'][0]+groups['omission'][0]
    stats = [count,len(witnesses),witnesses[0] if witnesses else -1]
    return [sqrt(x) for x in means],stats,parts


def verify(m,maps,records):
    def compare(key,values=(),tail=()):
        row = next(records).split()
        assert row[:len(key)]==list(map(str,key))
        assert row[len(key)+len(values):]==list(map(str,tail))
        for actual,value in zip(row[len(key):len(key)+len(values)],values,strict=True):
            assert isclose(float(actual),value,abs_tol=2e-14,rel_tol=0)
    for mode in ('Independent','Commit','Preview','Clear'):
        for schedule,times in TIMES.items():
            key = (m,mode,schedule)
            x,y = [history([maps[t][b] for t in times],mode) for b in (0,1)]
            compare(('bytes',*key,*x[:2],*y[:2]))
            for t,a,b in zip(times,x[2],y[2],strict=True):
                rms,stats,parts = scalar(maps[t],a,b)
                compare(('cell',*key,t),rms,stats)
                for label,(counts,part) in parts.items():
                    compare(('part',*key,t,label,*counts),[part])
                if (m,mode,schedule,t)==('analytic','Commit','Early',8):
                    compare(('primary','reversal' if stats[1] else 'absent'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from trace import inputs
    archive = iter((HERE/'pole.txt').read_text().splitlines())
    source = {(m,t):arr for t,m,arr in inputs()}
    for material in ('analytic','table','neural'):
        verify(material,{t:source[material,t] for t in (2,3,7,8,14)},archive)
    assert next(archive,None) is None
    print('PASS 48 byte streams, 96 views and 384 signed contributions')
