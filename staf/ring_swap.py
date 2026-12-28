"""Keep site and instant fixed while crossing normal and roughness sources."""
import runpy
from pathlib import Path
from itertools import product
import numpy as np
from ring_local import measure,EPS
from ring_sites import signals

EDGES = ('RR/NN','RN/NR','RR/RN','NR/NN','RR/NR','RN/NN')


def compare(a,b):
    ratio = a/b
    z = ratio[-1]
    lo,hi = min(ratio[:4]),max(ratio[:4])
    kind = 'tie' if min(abs(z-lo),abs(z-hi))<=EPS else (
        'low' if z<lo else 'high' if z>hi else 'inside')
    vals = []
    for n in (4,5):
        f = measure(a[:n],b[:n])
        assert abs(f-measure(b[:n],a[:n]))<EPS
        vals.append(f)
    assert vals[1]>=vals[0]-EPS
    if kind=='inside':
        assert abs(vals[0]-vals[1])<EPS
    return kind,*vals


def report():
    root = Path(__file__).resolve().parent
    study = runpy.run_path(str(root.parent/'acquisition/study.py'))
    model = study['load_model']()
    rows = {key:[] for key in EDGES}
    flat_count = 0
    panels = study['observations']()[:,0,:]
    assert panels.shape==(3,2)
    for rime in panels.flat:
        xy = {label:study['evaluate'](study['UV'],.85*rime,0,1,model,mode)
              for label,mode in zip('RN',('reference','neural'))}
        images = {}
        for n,r in product('RN',repeat=2):
            mixed = np.column_stack([xy[n][:,:3],xy[r][:,3]])
            images[n+r] = signals(study,mixed)
            for a in images[n+r]:
                assert compare(a,a)==('tie',0.,0.)
        for key in EDGES:
            x,y = key.split('/')
            rows[key].extend(compare(a,b) for a,b in zip(images[x],images[y],strict=True))
        flat = [signals(study,np.column_stack([np.tile([0.,0.,1.],(16,1)),v[:,3]]))
                for v in xy.values()]
        for a,b in zip(*flat,strict=True):
            _,four,five = compare(a,b)
            assert four==0 and a[-1]==b[-1]
            if abs(a[0]/b[0]-1)>1e-9:
                flat_count += 1
                assert five>EPS
    print('flat informative above cutoff',flat_count)
    print('edge low inside high tie median4 median5 increases panels max-change first')
    for key,data in rows.items():
        assert len(data)==96
        categories,x,y = zip(*data)
        change = np.subtract(y,x)
        if key=='RR/NN':
            assert categories.count('inside')==96
        grew = change>EPS
        count = np.any(grew.reshape(6,16),axis=1).sum()
        panel,uv = divmod(int(np.argmax(change)),16)
        label = ('one','four','continuous')[panel//2]+'-'+('AB','BA')[panel%2]+'-'+str(uv)
        print(key,*(categories.count(c) for c in ('low','inside','high','tie')),
              '%.9e %.9e'%(np.median(x),np.median(y)),int(grew.sum()),int(count),
              '%.9e'%change.max(),label)


if __name__=='__main__':
    report()
