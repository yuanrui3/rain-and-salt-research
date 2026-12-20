"""Invented inputs only. No storm data or shader calls."""
from fractions import Fraction as Q
from itertools import product
from inputs import channel, frost, gate, rounded, suppression


def test():
    assert gate(Q(0))==0 and gate(Q(5,4))==1
    assert 0 < gate(Q(5,8)) < 1
    assert frost(Q(4,5),Q(1))==Q(17,40)
    assert frost(Q(2),Q(1,2))==Q(17,40)
    assert rounded(Q(1,510))==Q(1,255)
    assert rounded(Q(1,511))==0 and rounded(Q(1))==1
    # Every coding boundary. Use integer code indices as the oracle.
    for i in range(255):
        threshold = Q(2*i+1,510)
        for side in (-1,0,1):
            assert 255*rounded(threshold+Q(side,10**9))==i+(side>=0)
    assert suppression(Q(1,2),Q(1,2),Q(0))=='same'
    for closed,tied in product((False,True), repeat=2):
        g = Q(0) if closed else Q(2,5)
        a,b = Q(0), Q(1,511 if tied else 510)
        assert suppression(a,b,g)==('closed' if closed else 'open',
                                    'tied' if tied else 'different')
        for byte,opened in product((False,True), repeat=2):
            delta = channel(a,b,g,byte,opened)
            expected = (1 if opened else g)*((0 if tied else Q(1,255)) if byte else b)
            assert delta==expected and channel(b,a,g,byte,opened)==-expected
    for byte in (False,True):
        wet = channel(Q(0),Q(1,3),Q(1),byte,False)
        dry = channel(Q(1,3),Q(2,3),Q(1),byte,False)
        assert wet==dry!=0 and wet-dry==0
    for x in (0.25, Q(-1), Q(8,7)):
        try:
            rounded(x)
        except ValueError:
            continue
        raise AssertionError('invalid input passed')


if __name__=='__main__':
    test()
    print('PASS exact gate, frost, code ties, suppression and cancellation')
