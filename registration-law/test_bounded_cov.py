"""Direct density integration and a small exhaustive optimization."""
from fractions import Fraction as F
from itertools import product
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
from test_fields import exact
import bounded_cov as a


def verify(fields,signs,amp,out):
    lo,hi = exact(fields,128,-1)
    for direction in (1,-1):
        rows,cols = [0]*256,[0]*256
        moment = low = high = 0
        for i,j in product(range(256),repeat=2):
            sign = signs[128*(i%128)+j%128]*direction
            if (i<128)!=(j<128):
                sign *= -1
            units = 2+int(2*amp)*sign
            assert 2-2*amp<=units<=2+2*amp
            rows[i] += units
            cols[j] += units
            moment += units*(2*i-255)*(2*j-255)
            low += min(sign*lo[i][j],sign*hi[i][j])
            high += max(sign*lo[i][j],sign*hi[i][j])
        assert set(rows+cols)=={512} and moment==0
        assert (amp*low/65536,amp*high/65536)==(out[:2] if direction==1 else (-out[1],-out[0]))
    assert out[1]==out[2]
    assert out[2]<F(1,10) if amp==F(1,2) else out[0]>F(1,10)


def tiny():
    lo = [[int((i+2*j)%5==1) for j in range(4)] for i in range(4)]
    hi = [[max(lo[i][j],int((i*j)%3==1)) for j in range(4)] for i in range(4)]
    scores = []
    for pattern in product((1,-1),repeat=4):
        if sum(pattern):
            continue
        score = 0
        for i,j in product(range(4),repeat=2):
            s = pattern[(i%2)*2+j%2]*(-1)**(i//2+j//2)
            score += hi[i][j] if s==1 else -lo[i][j]
        scores.append(score)
    assert max(scores)==a.design(lo,hi)[1][2]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tiny()
    stream = StringIO()
    with redirect_stdout(stream):
        a.report(verify)
    print(stream.getvalue(),end='')
    assert stream.getvalue() in Path(__file__).with_name('BoundedCov.md').read_text()
