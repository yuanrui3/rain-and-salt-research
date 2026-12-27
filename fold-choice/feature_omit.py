"""Conditional leave-one-pair-out drift reversals for fixed predictions."""
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice
import numpy as np
import feature_draw as fd


def direction(x):
    return (x>1e-9).astype(int)-(x< -1e-9).astype(int)


def omit(energy):
    n=len(energy)
    assert energy.ndim==3 and n>=2 and energy.shape[-1]==2
    assert np.isfinite(energy).all() and energy.min()>=0
    roots=np.sqrt((energy.sum(0)-energy)/(n-1))
    delta=roots[:,:,1]-roots[:,:,0]
    direct=np.array([np.sqrt(energy[np.arange(n)!=i].mean(0)) for i in range(n)])
    alt=direct[:,:,1]-direct[:,:,0]
    np.testing.assert_allclose(delta,alt,rtol=0,atol=1e-11)
    np.testing.assert_array_equal(direction(delta),direction(alt))
    return direction(delta)


def test():
    toy=np.array([[[1.,5.]],[[1.,0.]],[[1.,0.]]])
    np.testing.assert_array_equal(omit(toy).ravel(),[-1,1,1])
    toy[0,0,1]=2.
    np.testing.assert_array_equal(omit(toy).ravel(),[-1,0,0])
    np.testing.assert_array_equal(direction(np.array([-1e-9,1e-9])),[0,0])


def ids(mask):
    return ','.join(map(str,np.flatnonzero(mask))) or '-'


def evaluate():
    with redirect_stdout(StringIO()):
        x,_,ref,_,_=fd.study.inputs()
    archive=Path(__file__).with_name('feature-draw.txt').read_text().splitlines()
    assert len(ref)==164
    before=np.zeros((64,5),int)
    after=np.zeros((64,164,5),int)
    for k,labels,_ in islice(fd.score.assignments(),4):
        for seed in range(18024,18040):
            i=(seed-18024)*4+k
            with patch.object(fd.study,'features',lambda x,t:fd.features(x,t,seed)):
                q=fd.score.fit(x,ref,labels)
            energy=fd.base.energies(q,ref)
            score=fd.base.score(energy)[:,2]
            row=archive[1+i].split()
            assert row[:2]==[str(seed),str(k)]
            np.testing.assert_allclose(score,np.array(row[2:7],float),rtol=0,atol=1e-12)
            before[i]=direction(score)
            after[i]=omit(energy)
    assert before.all()
    return before,after


def report(before,after):
    flip=before[:,None,:]*after<0
    tie=after==0
    print('seed partition metric initial reversing_ids tied_ids')
    for i,j in np.argwhere((flip|tie).any(1)):
        print(18024+i//4,i%4,fd.base.NAMES[j],before[i,j],ids(flip[i,:,j]),ids(tie[i,:,j]))
    print('metric flip_cells flip_deletions flip_pairs tie_cells tie_deletions tie_pairs')
    for label,cols in zip((*fd.base.NAMES,'byte_union','continuous_union'),
                           [[0],[1],[2],[3],[4],[1,2],[3,4]],strict=True):
        def stats(mask):
            a=mask[:,:,cols].any(2)
            return a.any(1).sum(),a.sum(),a.any(0).sum()
        print(label,*stats(flip),*stats(tie))
    target=np.array([-1,1,1])
    initial=(before[:,:3]==target).all(1)
    joint=(after[:,:,:3]==target).all(2).sum(1)
    print('initial_joint never sometimes always')
    for v in (0,1):
        m=joint[initial==v]
        print(v,(m==0).sum(),((m>0)&(m<164)).sum(),(m==164).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    report(*evaluate())
