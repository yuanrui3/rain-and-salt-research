"""Independent rectangular SVD audit and table reconstruction."""
from math import isclose,sqrt
from pathlib import Path
import numpy as np
from lost_light import covariance,compare,summarize

L = np.array([[.6,0,.8],[.8,0,.6],[1.,0,0],[.8,.6,0],[.8,-.6,0],[.6,.48,.64]])


def audit(i,j,factor):
    keep = [k for k in range(6) if k not in (i,j)]
    matrix = L[keep]/np.where(L[keep,1:2]==0,1,factor)
    u,s,vt = np.linalg.svd(matrix,full_matrices=False)
    rank = int((s>1e-12).sum())
    if rank<3:
        return rank,s[-1],None
    q = np.vstack(([0.,1.,0.],L[i]))
    weights = ((q@vt.T)/s)@u.T
    np.testing.assert_allclose(weights@matrix,q,rtol=1e-11,atol=1e-11)
    return rank,s[-1],np.sum(weights**2,axis=1)


def run(doc):
    assert __debug__
    assert covariance([(0,1,1),(0,2,2),(0,0,0)])==(1,None)
    assert covariance([(1,0,0),(0,0,1),(1,0,1)])==(2,None)
    assert np.allclose(np.linalg.norm(L,axis=1),1)
    assert np.all(L @ np.array([1.,0.,1.])>0)
    designs = {}
    for i in range(6):
        cells = []
        for factor in (1,10):
            baseline,*other = compare(i,factor)
            assert baseline[:2]==(None,3)
            rank,s,reference = audit(i,None,factor)
            assert rank==3
            np.testing.assert_allclose(list(map(float,baseline[2])),reference,rtol=1e-9,atol=1e-9)
            cells.extend([s,*map(sqrt,baseline[2])])
            designs[i,factor] = (baseline[2],other)
        line = '| %d | '%(i+1)+' | '.join('%.5f'%x for x in cells)+' |'
        assert doc.splitlines().count(line)==1
    for factor in (1,10):
        data = {}
        print('factor',factor)
        print('target erased rank s Y P Y/base P/base')
        for i in range(6):
            base,other = designs[i,factor]
            for j,rank,values in other:
                k,s,reference = audit(i,j,factor)
                assert k==rank
                pair = i+1,j+1
                assert pair not in data and i!=j
                if rank<3:
                    assert values is reference is None
                    data[pair] = None
                    print(*pair,rank,'%.6f'%s,'deficient')
                    continue
                for v,w in zip(values,reference):
                    assert isclose(float(v),w,abs_tol=1e-9,rel_tol=1e-9)
                y,p = values
                row = dict(varY=y,varP=p,ratioY=y/base[0],ratioP=p/base[1])
                data[pair] = row
                print(*pair,rank,'%.6f'%s,*('%.6f'%sqrt(v) for v in row.values()))
        assert len(data)==30
        print('deficient',sum(v is None for v in data.values()))
        summarize(data)


if __name__=='__main__':
    run(Path(__file__).with_name('Sensitivity.md').read_text())
