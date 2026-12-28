"""Match each selected occurrence to a signature without the signature generator."""
import numpy as np
from drift_order_folds import S
from collections import Counter
from math import dist,hypot,isclose
from drift_order_power import HERE,decode,predictions,sha256
from drift_order_ratio import PLAN

assert __debug__ and sha256((HERE/'DriftOrderRatioPlan.md').read_bytes()).hexdigest()==PLAN
rows = (HERE/'drift-order-ratio.txt').read_text().splitlines()[1:]
assert len(rows)==6
selected = (HERE/'drift-order-loss.txt').read_text().splitlines()[16:]
gates = (HERE/'drift-order-gate.txt').read_text().splitlines()
counts = Counter()
observed = set()


def vector(x):
    return ((x[2]-x[0])-(x[3]-x[1])).ravel().tolist()


for k,x,f in predictions():
    for item in selected:
        fold,arm,pair,kind,opened,rms = item.split()
        if k!=int(fold):
            continue
        assert item not in observed
        observed.add(item)
        z = x[['main','both'].index(arm),int(pair)]
        v = vector(z)
        norm = hypot(*v)
        assert isclose(norm/4,float(rms),rel_tol=1e-11)
        assert (z[2]==z[0]).all()
        # Identify the two reversed pair-55 signatures by matching the
        # original dry-first endpoints to the archived frost codes.
        matches = []
        for i,line in enumerate(gates[1:4]):
            p,n,g,h,a,b,c,d,*rest = line.split()
            if pair!=p:
                continue
            ref = S.material(np.array([int(b),int(d)])/255,
                             np.full(2,float.fromhex(h)),'neural')[...,:3]
            if np.allclose(z[[1,3]],ref,atol=1e-15,rtol=0):
                matches.append(i)
        i, = matches
        for bits in [12,16]:
            w = vector(decode(z,bits))
            a,b = hypot(*w)/norm,dist(w,v)/norm
            row = rows[2*i+int(bits==16)].split()
            assert row[:4]==[str(i),pair,gates[i+1].split()[1],str(bits)]
            assert isclose(a,float(row[4]),rel_tol=1e-10) and isclose(b,float(row[5]),rel_tol=1e-10)
            assert int(row[6])==int(a<.5 or a>2 or b>.5)
            counts[i,bits]+=1
assert len(observed)==len(selected)==30
assert counts==Counter({(i,b):n for i,n in enumerate([11,15,4]) for b in [12,16]})
