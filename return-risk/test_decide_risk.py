from fractions import Fraction as Q
from math import sqrt
from decide_risk import interval,strict,pooled,verdict,smallest

assert pooled([(1,1),(.5,.25),(0,0)])==(1,1.25/3)
assert sqrt(pooled([(1,1),(.5,.25),(0,0)])[1])>.5
a,b = interval(.01,Q(1,10**20),True)
assert a<.1<b
assert interval(0,0,False)[0]==0
assert strict((.1,.1),(.099,.101))=='unresolved'
assert strict((.1,.1),(.1,.1))=='no'
assert strict((.1,.1),(.05,.06))=='yes'
args = (.05,.05),(.04,.06)
assert verdict((.03,.03),.2,.2,245780,*args)==('yes','yes')
assert verdict((.03,.03),.2,.2,245781,*args)==('no','no')
assert verdict((.045,.045),.2,.2,22,*args)==('yes','unresolved')
assert verdict((.045,.045),.21,.2,22,*args)==('no','no')
assert smallest({1:'no',4:'yes',8:'unresolved'})=='4'
assert smallest({1:'no',4:'unresolved',8:'yes'})=='unresolved'
assert smallest(dict.fromkeys((1,4,8),'no'))=='none'
print('PASS pooled losses, interval comparisons, budget boundary and unresolved optima')

# A rounded subtraction and rounded addition both hide this positive excess.
lo,hi = 1e-15,1.001e-12
assert hi-lo==1e-12 and lo+1e-12==hi
assert Q(hi)-Q(lo)>Q(1,10**12)
assert strict((hi,hi),(lo,lo))=='yes'
assert verdict((0.,0.),hi,lo,4,(1.,1.),(1.,1.))==('no','no')
from decimal import Decimal as D,localcontext
from math import nextafter,inf
cases = 0
with localcontext() as ctx:
    ctx.prec = 128
    for i in range(1,1001):
        x = i*1e-15
        y = x+1e-12
        for z in (nextafter(y,0.),y,nextafter(y,inf)):
            better = D(z)-D(x)>D('1e-12')
            assert strict((z,z),(x,x))==('yes' if better else 'no')
            ok = verdict((0.,0.),z,x,245780,(1.,1.),(1.,1.))
            assert ok==(('no','no') if better else ('yes','yes'))
            cases += 1
t = Q(1,10**12)
assert strict((t,t),(0,0))=='no'
assert verdict((0,0),t,0,245780,(1,1),(1,1))==('yes','yes')
print('PASS',cases,'decimal threshold comparisons plus exact equality')
