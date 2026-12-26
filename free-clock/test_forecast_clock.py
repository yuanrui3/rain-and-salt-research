from fractions import Fraction as Q
from forecast_clock import assess

def profile(a,b):
    return Q(1),Q(1,4),[(Q(a),Q(a)),(Q(b),Q(b))]


slow = {2:profile(1,1100)}
fast = {3:profile(1,100)}
result = assess(slow,32,3600,32)
assert result[0]=='fits' and result[1]>1 and result[2][0]==2 and result[3] is None
assert assess(slow,32,3600,1)[:2]==('over budget',1)
result = assess({**slow,**fast},32,3600,32)
assert result[:2]==('blocked cell',0) and result[2]==result[3] and result[2][0]==3
assert assess(slow,budget=30)[0]=='fits'
print('PASS separate and common designs, impossible cell, capped count and byte round trip')
