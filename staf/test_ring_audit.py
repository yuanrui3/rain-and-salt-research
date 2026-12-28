"""Independent floating traversal and permutation audit of the five-light bounds."""
from itertools import product,permutations
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def response(slopes,z,p):
    # Use incident and half-vector cosines in Cartesian coordinates.
    horizontal = slopes*z
    incident = .6*horizontal+.8*z
    cosine = (horizontal+3*z)/np.sqrt(10.)
    return incident*(.3+.5*cosine**p)/(z*(.3+.5*z**p))


def signals(idx,n,smooth):
    x = idx*101/(1000*n)
    y = (idx+1)*101/(1000*n)
    radius2 = np.sum((y if smooth else x)**2,axis=1,keepdims=True)
    z = 1/np.sqrt(1+np.minimum(1/99,radius2))
    q = np.hstack((y,-x) if smooth else (x,-y))
    return response(q,z,10.5 if smooth else 32/9)


def walk():
    parents = np.zeros((1,4),dtype=np.int64)
    offsets = np.array(list(product((1,0),repeat=4)))
    cutoff = ((1-.04777775795)/(1+.04777775795))**2
    total = 0
    nearest = 1.
    records = []
    for depth in range(1,13):
        n = 2**depth
        cells = (2*parents[:,None]+offsets).reshape(-1,4)
        total += len(cells)
        feasible = np.ones(len(cells),dtype=bool)
        for i in (0,2):
            a,b = cells[:,i:i+2].T
            feasible &= (a>=b)&((a*a+b*b)*99*101**2<=(1000*n)**2)
        valid = cells[feasible]
        upper = signals(valid[:,:2],n,True)
        lower = signals(valid[:,2:],n,False)
        value = np.min(upper/lower,axis=1)
        nearest = min(nearest,float(np.min(np.abs(value-cutoff))))
        parents = valid[value>cutoff]
        # Above exponent 16 the separate scalar cap is below the cutoff.
        assert .565052/.705<cutoff
        cap = max(float(value.max()),cutoff)
        error = (1-np.sqrt(cap))/(1+np.sqrt(cap))
        records.append((depth,total,len(cells)-len(valid),len(valid)-len(parents),
                        len(parents),cap,error))
    return records,nearest


def compare(records,text):
    rows = text.splitlines()[2:]
    assert len(records)==len(rows)==12
    for values,line in zip(records,rows):
        tokens = line.split()
        assert tuple(map(int,tokens[:5]))==values[:5]
        assert abs(float(tokens[5])-values[5])<1e-11
        assert abs(int(tokens[6])/1e10-values[6])<2e-10


def sorted_check():
    tilts = [(0.,0.),(.1,0.),(.07,.07),(.072,.036),(.03,-.09)]
    def site(s,r):
        x,y = s
        z = 1/np.sqrt(1+x*x+y*y)
        return response(np.array([x,-x,y,-y]),z,2/r**2-2)
    order = np.array(list(permutations(range(4))))
    count = 0
    for u,v,r,s in product(tilts,tilts,(.2,.4),(.6,.8)):
        a,b = site(u,r),site(v,s)
        optimum = np.max(np.min(a/b[order],axis=1))
        assert abs(optimum-np.min(np.sort(a)/np.sort(b)))<1e-13
        count += len(order)
    return count


def text_check(doc,box,tilt):
    floor = int(box.splitlines()[-1].split()[-1])
    estimate = tilt.splitlines()[-2].split()[3]
    assert estimate=='0.047777757954'
    assert ('between **%.5f%% and 4.77778%%**'%((floor//1000)/1e5)) in doc
    for line in box.splitlines()[2:]:
        d,total,_,_,live,_,low = line.split()
        if int(d) in (4,6,8,10,12):
            assert f'| {d} | {int(total):,} | {live} | {(int(low)//1000)/1e5:.5f}% |' in doc


if __name__=='__main__':
    data = (HERE/'ring-box.txt').read_text()
    result,distance = walk()
    compare(result,data)
    text_check((HERE/'RingBox.md').read_text(),data,(HERE/'ring-tilt.txt').read_text())
    for i in range(1,7):
        rows = data.splitlines()
        fields = rows[-1].split()
        fields[i] = '0'
        rows[-1] = ' '.join(fields)
        try:
            compare(result,'\n'.join(rows))
        except AssertionError:
            continue
        raise AssertionError('missed damaged field')
    print('permutations',sorted_check(),'minimum cutoff distance %.5e'%distance)
