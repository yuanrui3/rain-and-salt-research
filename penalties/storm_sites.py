"""Site-specific contributions to the existing timing comparison."""
from pathlib import Path
from itertools import combinations,product
from math import sqrt,fsum
import sys
import numpy as np

PANEL=(0,1,4,7,11,13)
ALL=tuple(range(16))
EPS=1e-9


def collect(root,details=None):
    sys.path.insert(0,str(root/'penalties'))
    import influence,packing
    expected=np.array(list(product((1,3,5,7),repeat=2)))/8
    assert np.array_equal(packing.audit.SURFACE.UV,expected)
    published={}
    for line in (root/'penalties/packing.txt').read_text().splitlines():
        parts=line.split()
        if parts and parts[0] in ('main','both'):
            for tag,v in zip(('byte','continuous'),parts[2:4]):
                published[parts[0],tag,parts[1]]=float(v)
    assert len(published)==8
    folds,scores,images=influence.predictions()
    assert np.bincount(folds).tolist()==[45,42,39,38]
    output={}
    for (arm,q,_,_),image in zip(scores,images[1:]):
        if arm not in ('main','both'):
            continue
        assert image[2]==100
        assert np.array_equal(image[0].reshape(-1,16,2),np.broadcast_to(expected,(164*4,16,2)))
        for tag,m in zip(('byte','continuous'),packing.channels(q,image)):
            assert m.shape==(164,4,16,4)
            for name,values in [('rough',m[...,3:]),('normal',m[...,:3])]:
                delta=packing.drift(values)
                energy=(delta*delta).sum(axis=-1).mean(axis=0)
                # Independently regroup the differences and accumulate
                # each location in scalar arithmetic.
                alternate=[]
                for j in ALL:
                    total=fsum(((float(c)-float(a))-(float(d)-float(b)))**2
                               for t in values[:,:,j,:] for a,b,c,d in zip(*t))
                    alternate.append(total/164)
                np.testing.assert_allclose(energy,alternate,atol=1e-20,rtol=1e-11)
                key=(arm,tag,name)
                assert abs(sqrt(energy.mean())-published[key])<=1.01e-9
                assert abs(sqrt(fsum(alternate)/16)-published[key])<=1.01e-9
                if details is not None:
                    # Each array retains the storm axis for a separate
                    # missing-site sensitivity calculation.
                    other=np.array([[fsum(((float(c)-float(a))-(float(d)-float(b)))**2
                                         for a,b,c,d in zip(*t[:,j,:])) for j in ALL]
                                    for t in values])
                    primary=(delta*delta).sum(axis=-1)
                    np.testing.assert_allclose(primary,other,rtol=1e-10,atol=1e-19)
                    details[key]=primary,other
                output[key]=energy,alternate
    assert output.keys()==published.keys()
    return output


def direction(x):
    return int(x>EPS)-int(x< -EPS)


def evaluate(main,both):
    def scores(sites):
        x,y=[sqrt(fsum(v[i] for i in sites)/len(sites)) for v in (main,both)]
        return x,y,y-x
    full=scores(ALL)
    panel=scores(PANEL)
    sign=direction(full[2])
    assert sign!=0
    leave={i:scores(tuple(j for j in PANEL if i!=j))[2] for i in PANEL}
    worst=min(PANEL,key=lambda i:(sign*leave[i],i))
    counts=[]
    for width in (5,6):
        tally=[0,0,0]
        for sites in combinations(ALL,width):
            tally[direction(scores(sites)[2])+1]+=1
        counts.append(tuple(tally))
    shifts=[float(y)-float(x) for x,y in zip(main,both)]
    return (full,panel,(min(leave.values()),max(leave.values()),worst,
                        sum(direction(v)==sign for v in leave.values())),
            *counts,(min(shifts),max(shifts)))


if __name__=='__main__':
    values=collect(Path(__file__).resolve().parents[1])
    for tag,name in product(('byte','continuous'),('rough','normal')):
        print(tag,name,evaluate(*(values[m,tag,name][0] for m in ('main','both'))))
