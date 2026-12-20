"""Invented surfaces only. No learned arrays or contact observations."""
import numpy as np
from signal_controls import close, illuminate, response


def run():
    # Include a back-facing normal for the synthetic clipping test.
    fields = np.array([[0,0,1,.1],[0,0,-1,.9],[1,0,0,.2],[.6,0,.8,.87]])
    light,stats = illuminate(fields)
    assert light.shape==(4,12) and stats[0]>=12 and stats[2]>=12
    assert (light[1]==0).all()
    for wrong in ([0,0,1,0],[0,0,1,1],[np.nan,0,0,.5]):
        try:
            illuminate([wrong])
        except ValueError:
            continue
        else:
            raise AssertionError(wrong)
    x,y = np.indices((17,13))
    for raw in (np.ones((17,13)),3*x-7*y+2,(x==8)*(y==6)*1.):
        pair = np.stack((np.zeros_like(raw),raw))
        for width in (0,5):
            observed = response(pair,width)
            if raw.sum()==1:
                a,b = width/80,1-width/40
                expected = np.zeros((15,11))
                expected[6:9,4:7] = np.outer([a,b,a],[a,b,a])
            else:
                expected = raw[1:-1,1:-1]
            close(observed,expected)
            close(response(pair[::-1],width),-expected)
    print('PASS constant, ramp, impulse, branch exchange, clipping and invalid inputs')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
