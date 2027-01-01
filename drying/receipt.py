"""Direct substitution. No parameter estimator or archive reader."""
from fractions import Fraction as F


def validate(t,u,v,w,count,expected):
    for j in range(1,count+2):
        low=F(1,2**j)
        a,b=F(3,10)+low/2,F(4,10)+F(3,10)*low
        before=F(3,10)+u*low
        after=v+w*t**j
        assert min(a,b,before,after)>0
        error=a*after-b*before
        if j<=count:
            assert error==0
            assert a*(after+t**j/1000)!=b*before
            if count==3:
                assert 95*before<=100*a<=105*before
            if j==1:
                assert abs(100*a-100*before)>(5 if count==4 else 1)*before
        else:
            assert error==expected*before and error!=0


if __name__=='__main__':
    assert __debug__
    validate(F(49,100),F(3116,6725),F(91567,228650),F(60000,224077),3,F(3573,70792000))
    validate(F(51,100),F(2884,5275),F(206401,516950),F(60000,175763),3,-F(4527,56408000))
    validate(F(22,53),F(1408,4295),F(106681,266290),F(446631,2929190),4,F(6237,59887880))
    print('PASS three rational substitutions and perturbed controls')
