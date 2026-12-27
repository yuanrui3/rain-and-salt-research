"""Fabricated phase and grid controls with exact dyadic averages."""
import numpy as np
from full_cross import summarize, sign


def check():
    i,p,g = np.indices((512,4,4))
    k = i%4
    for x,expected,counts,span in [
        (0*i+2,[2]*5,(0,512,0),(2,2)),
        ((p==k)*1.,[1,.25,.25,1,.25],(512,0,0),(.25,.25)),
        ((g==k)*1.,[1,.25,1,.25,.25],(512,0,0),(.25,.25)),
        ((g==p)*1.,[1,1,.25,.25,.25],(512,0,0),(0,1)),
        (-1.*(g==k)*(p==k),[-1,-.25,-.25,-.25,-1/16],(0,0,512),(-.25,0)),
        (p,[1.5]*5,(256,0,256),(0,3)),
        (g,[1.5]*5,(256,0,256),(0,3))]:
        m,c,s = summarize(x)
        np.testing.assert_array_equal(m[:5],expected)
        assert c==counts and s==span
    assert [sign(x*1e-10) for x in (-2,-1,0,1,2)]==[-1,0,0,0,1]
    for bad in (p[:511],g[:,:,:3],np.ma.masked_equal(i,17),np.where(i==1,np.nan,g)):
        try:
            summarize(bad)
        except ValueError:
            continue
        raise AssertionError('accepted incomplete inputs')


if __name__=='__main__':
    check()
    print('PASS seven exact examples, sign boundaries and four incomplete arrays')
