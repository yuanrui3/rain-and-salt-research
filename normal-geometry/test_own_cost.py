"""Test record boundaries and cross-check predicted replay with scalar inference."""
import numpy as np
from own_cost import collect,encode,decode,compare
from test_replay_cost import scalar
from state_replay import support
from contextlib import redirect_stdout
from io import StringIO


def main():
    rows = collect()
    data = [rows['own',k][0] for k in ('main','both')]
    for width in (4,8):
        for bits in range(8,17):
            raw = encode(data,bits,width)
            for bad in (raw[:-1],raw+b'0'):
                try:
                    decode(bad,bits,width)
                except ValueError as exc:
                    assert str(exc)=='length'
                else:
                    raise AssertionError('length')
            fields,_,_ = decode(raw,bits,width)
            for i in reversed(range(164)):
                start = width*1043+i*(8+bits)
                k = i%8
                site = (i//8+bits)%16
                n = (1<<bits)-1
                frost = ((int.from_bytes(raw[start+8:start+8+bits],'big')>>(bits*(7-k)))&n)/n
                expected = scalar(raw,0,width,frost,support(raw[start+k]),site)
                np.testing.assert_allclose(fields[k//4][i,k%4,site],expected,rtol=0,atol=1e-12)
    original = [rows['own',k][1] for k in ('main','both')]
    with redirect_stdout(StringIO()) as out:
        assert not compare('swap',original,original[::-1])
    assert out.getvalue().splitlines()[-1].endswith(' 1 1')
    print('PASS widths, record sizes, 2952 scalar reads and two induced reversals')


if __name__=='__main__':
    main()
