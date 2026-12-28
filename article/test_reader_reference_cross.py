"""Check every prefix and final state and independently reconstruct the scoring."""
from math import fsum,dist
from reader_reference_cross import build,score,PATHS,METHODS,obs,np,ice,interaction,label,main,HERE
from reader_coarse import codes,smooth,UV,redirect_stdout,StringIO

def ten(z,event):
    h,r=map(float,z)
    x,y,d,a,w,s,c,v,p,rh,f=map(float,event)
    assert d>0 and d%10==0
    s=max(s,0)
    dark=1-smooth(6*s)
    rain=max(p,0)*smooth(.5+.5*a)
    wind=max(0,v)*(.12+.88*(x+y-x*y))
    air=11+.34*wind+1.16*rain
    mix=.57+2.15*x+.34*wind+.9*rain
    radiation=224*s*(1-.72*min(1,max(0,c)))-20*dark*(1-.84*min(1,max(0,c)))
    flux=10*(radiation+air*a+mix*max(w,0))/306000
    damp=1+10*(air+mix)/(4186000*(.025+.255*x*x))
    goal=min(1,max(0,min(1,max(0,rh/100))*dark*smooth(-a/3)+.4*(p-rain)+f))
    alpha=min(1,(.23+.8*s+.22*rain+.12*max(0,a))/360)
    for _ in range(int(d)//10):
        h+=flux
        if h>=0:
            h/=damp
            r=0.
        else:
            r+=alpha*(goal-r)
    return h,r

def step(z,event,d):
    return ten(z,event) if d==10 else obs.propagate(z,np.delete(event,1),event[1])

def summaries(state,cover,mode):
    g=smooth((cover/255-.04)/.9)
    m=ice.evaluate(UV,codes(state)[1]/255,100,g,net,mode)
    return max(-float(state[0]),0.),m

def delta(u,v):
    return u[0]-v[0],u[1]-v[1]

def loss(p,t):
    a,m=delta(p,t)
    return [abs(a),fsum(abs(row[3]) for row in m)/16,
            fsum(dist(row[:3],(0,0,0)) for row in m)/16]

assert __debug__
net=ice.load_model()
events,history,targets,preds=build()
changes,errors=score(targets,preds)
assert changes[10,2]==(0,0,1)
assert list(label(np.array([-2.,0.,2.])))==[-1,0,1]
assert interaction(dict(zip(PATHS,[1,2,4,9])))==4
x=(1.,np.ones((16,4)))
y=(0.,np.zeros((16,4)))
assert loss(delta(x,x),delta(y,y))==[0.,0.,0.]
assert loss(delta(x,y),delta(y,x))[:2]==[2.,2.]
initial,source=obs.pond.generate('train')
chosen=[i for i,row in enumerate(source) if int(row[3,2]) in (1440,1920,2400,2880,3360)]
np.testing.assert_array_equal(events,source[chosen])
replayed={}
for i,idx in enumerate(chosen):
    for a in [2,10]:
        z=initial[idx]
        for j in range(3):
            z=step(z,source[idx,j],a)
            for b in [2,10]:
                np.testing.assert_allclose(z,history[a,b][i,j+1],rtol=0,atol=1e-10)
        for b in [2,10]:
            u=step(z,source[idx,3],b)
            np.testing.assert_allclose(u,history[a,b][i,4],rtol=0,atol=1e-10)
            assert codes(u)==codes(targets[a,b][i//2,i%2])
            replayed[a,b,i]=u

observed={k:[0,0,0] for k in PATHS}
for i in range(164):
    gates=[codes(replayed[10,10,2*i+j])[0] for j in range(2)]
    forecasts={}
    for method in METHODS:
        u=[summaries(v,gates[j%2],'neural') for j,v in enumerate(preds[method][i])]
        forecasts[method]=[delta(u[0],u[1]),delta(u[2],u[3])]
    for a,b in PATHS:
        pair=[]
        for j in range(2):
            row=2*i+j
            z=replayed[a,b,row]
            c,f=codes(z)
            pair.append(summaries(z,c,'reference'))
            c0,f0=codes(replayed[10,10,row])
            for l,flag in enumerate((c!=c0,smooth((c/255-.04)/.9)!=smooth((c0/255-.04)/.9),f!=f0)):
                observed[a,b][l]+=int(flag)
        target=delta(*pair)
        for method,seq in forecasts.items():
            check=np.mean([loss(p,target) for p in seq],axis=0)
            np.testing.assert_allclose(check,errors[a,b][method][i],atol=2e-10,rtol=0)
assert all(tuple(observed[k])==changes[k] for k in PATHS)
assert list((label(errors[10,2]['both']-errors[10,2]['main'])!=
             label(errors[10,10]['both']-errors[10,10]['main'])).sum(0))==[0,1,1]
with redirect_stdout(StringIO()) as buf:
    main()
for current,saved in zip(buf.getvalue().splitlines(),(HERE/'reader-reference-cross.txt').read_text().splitlines(),strict=True):
    if 'e-' in saved:
        p,q=current.split(),saved.split()
        assert p[:-3]==q[:-3]
        np.testing.assert_allclose(list(map(float,p[-3:])),list(map(float,q[-3:])),atol=2e-12,rtol=0)
    else:
        assert current==saved
