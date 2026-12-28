"""Decimal event solutions and a direct replay of the material and target bounds."""
from decimal import Decimal as D,localcontext
from itertools import product
from math import dist,fsum
from reader_limit import continuous,main,HERE,score,cases,bounds,F,np,METHODS,obs
from reader_coarse import codes,ice,UV,smooth,redirect_stdout,StringIO

def unit(x):
    return min(D(1),max(D(0),x))

def ramp(x):
    u=unit(x)
    return u*u*(3-2*u)

def propagate(state,hours,power,damping,rate,goal):
    heat,rime=state
    if heat<0:
        end=heat+hours*power
        if end<0:
            return end,goal+(rime-goal)*(-rate*hours).exp()
        hours+=heat/power
        heat=D(0)
    equilibrium=power/damping
    end=equilibrium+(heat-equilibrium)*(-damping*hours).exp()
    if end>=0:
        return end,D(0)
    assert power<0
    crossing=((heat-equilibrium)/(-equilibrium)).ln()/damping
    remaining=hours-crossing
    return power*remaining,goal*(1-(-rate*remaining).exp())

def block(row,state):
    x,fetch,sec,air,water,sun,cloud,wind,rain,rh,frost=map(lambda v:D(float(v)),row)
    sun=max(D(0),sun)
    night=1-ramp(6*sun)
    liquid=max(D(0),rain)*ramp((air+1)/2)
    flow=max(D(0),wind)*(D('.12')+D('.88')*(x+fetch-x*fetch))
    h=11+D('.34')*flow+D('1.16')*liquid
    w=D('.57')+D('2.15')*x+D('.34')*flow+D('.9')*liquid
    radiation=224*sun*(1-D('.72')*unit(cloud))-20*night*(1-D('.84')*unit(cloud))
    power=(radiation+h*air+w*max(D(0),water))*3600/306000
    damping=(h+w)*3600/(4186000*(D('.025')+D('.255')*x*x))
    rate=D('.23')+D('.8')*sun+D('.22')*liquid+D('.12')*max(D(0),air)
    goal=unit(unit(rh/100)*night*ramp(-air/3)+D('.4')*(rain-liquid)+frost)
    return propagate(state,sec/3600,power,damping,rate,goal)

def encoded(state):
    depth=max(-state[0],D(0))
    cover=int(255*ramp(depth/D('1.25'))+D('.5'))
    frost=int(255*D('.85')*state[1]*ramp(depth/D('1.6'))+D('.5'))
    return cover,frost

def replay(events,path):
    start,source=obs.pond.generate('train')
    selected=[i for i,blocks in enumerate(source) if blocks[3,2] in (1440,1920,2400,2880,3360)]
    np.testing.assert_array_equal(source[selected,:4],events)
    assert path.shape==(328,5,2)
    errors=[]
    result=[]
    for i,idx in enumerate(selected):
        z=tuple(D(float(v)) for v in start[idx])
        np.testing.assert_array_equal(start[idx],path[i,0])
        for j in range(4):
            z=block(source[idx,j],z)
            errors.extend(abs(float(v)-w) for v,w in zip(z,path[i,j+1],strict=True))
            assert encoded(z)==codes(path[i,j+1])
        result.append(z)
    assert max(errors)<1e-10
    return result,max(errors)

def independent(z,gate,shader,net):
    cover=codes(gate)[0]
    frost=codes(z)[1] if shader=='neural' else encoded(z)[1]
    vals=ice.evaluate(UV,frost/255,100,smooth((cover/255-.04)/.90),net,shader)
    return max(0.,-float(z[0])),vals

def errors(v):
    a,b,c,d=v
    m=a[1]-b[1]-(c[1]-d[1])
    return (abs((a[0]-b[0])-(c[0]-d[0])),fsum(abs(r[3]) for r in m)/16,
            fsum(dist(r[:3],(0,0,0)) for r in m)/16)

def material(states,t,p):
    _,archive=score(t,p)
    net=ice.load_model()
    for i in range(164):
        truth=[independent(z,z,'reference',net) for z in states[2*i:2*i+2]]
        for key in METHODS:
            a=[independent(z,t[10,10][i,j%2],'neural',net) for j,z in enumerate(p[key][i])]
            left,right=errors(a[:2]+truth),errors(a[2:]+truth)
            np.testing.assert_allclose([(u+v)/2 for u,v in zip(left,right,strict=True)],
                                       archive[0,0][key][i],rtol=0,atol=1e-10)

def evaluate(r,values):
    total=F(0)
    for i,(a,b,x,y) in enumerate(r):
        v=values[i//2]
        assert min(x,y)<=v<=max(x,y)
        total+=abs(b-v)-abs(a-v)
    return total/len(r)

def trace(r):
    limits,chosen=bounds(r)
    for j in range(2):
        assert evaluate(r,[v[j][1] for v in chosen])==limits[1+j]
    return limits

assert __debug__
with localcontext() as ctx:
    ctx.prec=64
    for h,power,sign in [(-1,2,1),(1,-2,-1),(-2,1,-1),(2,-1,1)]:
        state=propagate((D(h),D(0)),D(1),D(power),D(1),D(1),D('.6'))
        assert state[0]*sign>0 and ((state[1]>0)==(sign<0))
    e,path,t,p=continuous()
    decimal_states,largest=replay(e,path)
    material(decimal_states,t,p)
for step in (2,10):
    limits=trace(cases({(10,10):t[step,step],(2,2):t[0,0]},p))
    assert limits[0]<0<limits[-1] and limits[1]<0
    assert (limits[2]<0)==(step==2)
toy=[tuple(map(F,row)) for row in [(0,2,0,2),(2,0,0,2),(1,0,-1,2),(1,2,-1,2)]]
assert trace(toy[:2])[1:3]==(0,0)
grid=[evaluate(toy,v) for v in product(map(F,range(3)),map(F,range(-1,3)))]
assert trace(toy)[1:3]==(min(grid),max(grid))
with redirect_stdout(StringIO()) as buf:
    main()
for a,b in zip(buf.getvalue().splitlines(),(HERE/'reader-limit.txt').read_text().splitlines(),strict=True):
    if a.startswith('outside_discrete_span_binary64'):
        # Last-bit differences can move points across an endpoint.
        assert a.split()[0]==b.split()[0]
    elif 'e-' in b:
        for x,y in zip(a.split(),b.split(),strict=True):
            if 'e-' in y and y[0] in '-0123456789':
                assert abs(float(x)-float(y))<2e-12
            else:
                assert x==y
    else:
        assert a==b

# Recompute outside counts from branch contrasts and check the local run.
distances=[]
for i in range(164):
    def contrast(j):
        u,v=t[j,j][i]
        return F(max(0.,-float(u[0]))-max(0.,-float(v[0])))
    lo,hi=sorted((contrast(2),contrast(10)))
    distances.append(max(lo-contrast(0),contrast(0)-hi,F(0)))
assert sum(d>0 for d in distances)==int(buf.getvalue().splitlines()[-2].split()[1])
assert sum(d>F(1,10**9) for d in distances)==52
