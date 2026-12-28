"""Check the sets behind two reported counts and signed decomposition."""
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path[:0]=[str(ROOT/'footprint'),str(ROOT/'contact')]
from replay import replay,shade,XY
from reference import POINTS,oracle

PLAN='53c7854693b2d2c8892c3a97dce2369e5cae60b6e7d4d07199bf125ef228328f'
TIMES=(10,12,13,14,16)

def histories(t):
    off,on=oracle(t)[0]
    assert np.array_equal(POINTS,XY)
    states=[]
    for first,stamp in [(True,True),(False,True),(True,False),(False,False)]:
        values=[]
        for x,y in POINTS:
            base=0 if y<0 else (2 if x<=0 else 4)
            added=(8 if first or x>0 else 4) if stamp and 4*x*x+9*y*y<=144 else 0
            values.append(max(0,base+added-(t-8))/16 if t<14 else 0.)
        z=np.array(values)
        for n in (1,2,4,8):
            q,flag=replay(first,stamp,t,n)
            assert np.array_equal(q,z) and flag==(stamp and t<16)
        states.append(z)
    a,b,c,d=states
    assert np.array_equal(b,on) and np.array_equal(d,off) and np.array_equal(c,d)
    return np.array(states)

def archive(name):
    return {int(row[0]):row for row in map(str.split,(ROOT/name).read_text().splitlines()) if row and row[0] in set(map(str,TIMES)) and row[1]!='neural' and row[1][0].isdigit()}

def main():
    assert __debug__ and sha256((HERE/'ReaderActionPlan.md').read_bytes()).hexdigest()==PLAN
    order=archive('footprint/foot-boundary.txt')
    omission=archive('contact/results.txt')
    print('seconds shared omission intersection both_changed')
    print('seconds channel direct order omission gap sites_positive')
    for t in TIMES:
        films=histories(t)
        a,b,c,d=films
        shared=(a>0)&(b>0)
        changed=b!=d
        assert shared.sum()==int(order[t][3]) and changed.sum()==int(omission[t][3])
        assert (a!=b).sum()==int(order[t][2]) and ((b>0)&(d>0)).sum()==int(omission[t][4])
        print(t,shared.sum(),changed.sum(),(shared&changed).sum(),((a!=b)&changed).sum())
        material=np.array([shade(z,z>0) for z in films])
        for key,data in [('film',films[:,:,None]),('rough',material[:,:,3:]),('normal',material[:,:,:3])]:
            a,b,c,d=data
            x,y,z=a-c,a-b,b-d
            assert abs(x-y-z).max()<=1e-12
            h,i,j=[np.linalg.norm(v,axis=1) for v in (x,y,z)]
            gap=i+j-h
            assert gap.min()>=-1e-12
            if t>=14:
                assert not (h+i+j).any()
            print(t,key,*(f'{v.mean():.14f}' for v in [h,i,j,gap]),(gap>1e-12).sum())

if __name__=='__main__':
    main()
