"""An invented angular averaging ambiguity. No measured data or fitted parameters."""
from fractions import Fraction as F

A = F(1,4)
B = F(1,2)
LOW,HIGH = F(1,64),F(1,32)
STATES = {
    'rising': ((F(1,2),LOW),(F(3,8),HIGH)),
    'falling': ((F(1,4),HIGH),(F(3,4),LOW)),
    'stable_light': ((F(1,2),LOW),(F(1,2),F(3,128))),
    'stable_material': ((F(1,2),LOW),(F(3,4),LOW)),
}


def response(light,material):
    """Cosine coefficients at orders 0, 1 and 4 after circular convolution."""
    assert 0<light<=1-A and 0<16*material<=B and B+material<1
    return F(1),A*B/2,light*material/2


def bounds(observed_ratio,light_low,light_high):
    """An enclosure for the coefficient ratio, without a prior on its scale."""
    if not (observed_ratio>0 and 0<light_low<=light_high):
        raise ValueError('positive ordered bounds required')
    return observed_ratio/light_high,observed_ratio/light_low


def audit():
    reference = F(1,2)
    signs = {}
    for key,(before,after) in STATES.items():
        u,v = response(*before),response(*after)
        assert u==(1,F(1,16),F(1,256))
        assert v==(1,F(1,16),F(3,512))
        assert after[0]/before[0]*after[1]/before[1]==v[2]/u[2]==F(3,2)
        signs[key] = response(reference,after[1])[2]-response(reference,before[1])[2]
    assert signs==dict(rising=F(1,256),falling=-F(1,256),
                       stable_light=F(1,512),stable_material=0)
    assert bounds(F(3,2),F(3,4),F(3))==(F(1,2),2)
    assert bounds(F(3,2),1,F(3,2))[0]==1
    assert bounds(F(3,2),1,F(149,100))[0]>1
    assert bounds(F(3,2),F(151,100),2)[1]<1
    return signs


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name,value in audit().items():
        print(name,value)
