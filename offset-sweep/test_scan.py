"""Check global common-offset scoring on invented channels and tied jumps."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np

from scan import scan,SCALE
from measure import verify_moments,verdict,report


def verify(seed,step,n):
    rng = np.random.default_rng(seed)
    x = rng.integers(0,30*SCALE//step+1,(2,n,4))*step
    x[:,:2] = 0
    x[:,2] = x[0,2]
    banks = rng.normal(size=(x.size,2,16,4))
    records = list(scan(x,banks,30))
    moments = np.zeros((2,n),dtype=np.int64)
    previous = 0
    for a,b,actual,acc in records:
        assert a==previous and a<b
        previous = b
        code = (x+b-1)//SCALE
        delta = code @ np.array([-1,1,1,-1])
        moments += (b-a)*delta**2
        np.testing.assert_array_equal(acc,moments)
        for fit in range(2):
            vectors = []
            for j in range(n):
                z = [banks[(fit*n+j)*4+k,code[fit,j,k]-x[fit,j,k]//SCALE] for k in range(4)]
                vectors.append(z[2]-z[3]-z[0]+z[1])
            for sub,sel in enumerate([list(range(n)),[j for j in range(n) if j!=30]]):
                y = np.array(vectors)[sel]
                den = np.sqrt(len(sel))
                expected = [np.linalg.norm(delta[fit,sel])/(255*den),
                            np.linalg.norm(y[:,:,3])/(4*den),
                            np.linalg.norm(y[:,:,:3])/(4*den)]
                np.testing.assert_allclose(actual[sub,fit],expected,rtol=0,atol=1.e-12)
    assert previous==SCALE
    verify_moments(x,moments)
    return len(records)


def decisions():
    assert verdict([500656,498688,656],656)==('no_majority_established','no_reversal_established')
    assert verdict([500657,498686,657],656)==('majority','reversal')
    bounds = np.array([[0,500000],[500000,750000],[750000,1000000]])
    diffs = np.tile(np.array([[1.,1.,1.],[-1.,-1.,-1.],[1.,-1.,0.]])[:,None,:],(1,2,1))
    stream = StringIO()
    with redirect_stdout(stream):
        report(bounds,diffs,1)
    lines = stream.getvalue().splitlines()
    for offset in (2,6):
        for i in range(3):
            assert float(lines[offset+i].split()[2])==-1.
        assert list(map(int,lines[offset+3].split()[6:9]))==[500000,250000,250000]


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    decisions()
    sizes = [verify(571,step,32) for step in (250000,10000,1)]
    print('PASS synthetic sweeps',*sizes,'and decision boundaries')
