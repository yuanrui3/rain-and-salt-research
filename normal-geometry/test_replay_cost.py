"""Check full byte counts and direct single-site reads without the vector decoder."""
from math import fsum,hypot,tanh
from struct import unpack_from
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from replay_cost import pack,read,recover,alt
from state_replay import support


def scalar(raw,offset,width,frost,gate,site):
    fmt = '<f' if width==4 else '<d'
    def at(i):
        return unpack_from(fmt,raw,width*i)[0]
    v = [at(915+8*site+i) for i in range(8)]+[2*frost-1]
    for inputs,outputs in [(9,24),(24,24),(24,3)]:
        assert len(v)==inputs
        bias = offset+inputs*outputs
        w = [fsum(t*at(offset+i*outputs+j) for i,t in enumerate(v))+at(bias+j) for j in range(outputs)]
        v = [tanh(x) for x in w] if outputs==24 else [max(-1.5,min(1.5,x)) for x in w]
        offset = bias+outputs
    assert offset==915
    g = frost*gate
    x,y = .14*g*v[0],.14*g*v[1]
    length = hypot(x,y,1)
    return x/length,y/length,1/length,.09+.42*g+.16*g*v[2]


def main():
    with redirect_stdout(StringIO()):
        inputs = recover()
        j = alt.S.packed(alt.study.inputs()[2])[...,0]
    for width in (4,8):
        raw = pack([inputs[k][0] for k in ('main','both')],j,13,width)
        assert len(raw)==1043*width+164*15
        fields = read(raw,13,width,2)
        for i in reversed(range(164)):
            start = 1043*width+i*15
            for k in (0,1):
                cell = (i+k)%4
                site = (i+5*k)%16
                bits = int.from_bytes(raw[start+2:start+15],'big')
                f = ((bits>>(13*(7-4*k-cell)))&8191)/8191
                g = support(raw[start+cell%2])
                expected = scalar(raw,0,width,f,g,site)
                np.testing.assert_allclose(fields[k][i,cell,site],expected,rtol=0,atol=1e-12)
    print('PASS direct bit reads and 656 scalar material evaluations')


if __name__=='__main__':
    main()
