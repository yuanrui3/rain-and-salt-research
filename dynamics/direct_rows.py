"""Segment projection on archived idle predictions. No training."""
from pathlib import Path
from hashlib import sha256
import math
import numpy as np

assert __debug__
p=Path(__file__).resolve().parent/'predictions.npz'
assert sha256(p.read_bytes()).hexdigest()=='9b896e00c716f17bfa581baf3fbbcc27f7efd31d60edd0589eb87836f3ed0fcd'
limits={('test','coarse'):(0,1/6190),('test','stream'):(3537/6190,3539/6186),
        ('longer','coarse'):(0,1/3390),('longer','stream'):(1879/3390,1881/3386)}
with np.load(p,allow_pickle=False) as z:
    assert np.array_equal(z['group'],np.repeat(np.arange(768),2))
    assert np.array_equal(z['wet_first'],np.tile([True,False],768))
    for (group,model),(low,high) in limits.items():
        mask=z['split']==group
        assert mask.sum()==256 and np.array_equal(mask[::2],mask[1::2])
        a,b,x=(z[name][mask,2].astype(float) for name in ('fine','finer',model))
        assert all(np.isfinite(v).all() for v in (a,b,x))
        projected=np.clip(x,np.minimum(a,b),np.maximum(a,b))
        length=math.fsum(abs(a-b))
        share=math.fsum(abs(projected-a))/length
        assert low<=share<=high
        via_means=(1+(math.fsum(abs(a-x))-math.fsum(abs(b-x)))/length)/2
        assert abs(via_means-share)<1e-12
        print(group,model,share)
        group_name = {'test':'Ordinary','longer':'Longer events'}[group]
        entries, = [line for line in p.with_name('Movement.md').read_text().splitlines()
                    if line.startswith('| '+group_name+' |') and line.count('|')==4]
        cell=entries.split('|')[2 if model=='coarse' else 3].strip()
        assert cell==f'{100*share:.5f}%'
        # Independent exact arithmetic on binary endpoint values.
        from fractions import Fraction as Q
        total = toward = Q(0)
        for r,s,y in zip(a,b,x):
            old,new,prediction = map(Q.from_float, map(float,(r,s,y)))
            total += abs(old-new)
            if (new-old)*(prediction-old)>0:
                toward += min(abs(new-old),abs(prediction-old))
        exact = toward/total
        assert abs(float(exact)-share)<1e-14
        assert (exact==0)==(group=='test' and model=='coarse')
        assert round(10**7*exact)==int(Q(cell[:-1])*10**5)
