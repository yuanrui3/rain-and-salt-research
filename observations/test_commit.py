"""Replay all histories as a binary tree and score branch contrasts directly."""
from contextlib import redirect_stdout
from io import StringIO
from commit import np,pond,fixture,advance_batch,report,evaluate,HERE,sha256,PLAN
from ice import evaluate as shade,load_model
from study import propagate

def close(x,y,tol=1e-12):
    np.testing.assert_allclose(x,y,atol=tol,rtol=0)

def rejected(z,e,m,model):
    try:
        advance_batch(z,e,m,model)
    except AssertionError:
        return
    raise AssertionError('invalid schedule accepted')

assert __debug__ and sha256((HERE/'CommitPlan.md').read_bytes()).hexdigest()==PLAN
z,e,model,ten,two=fixture()
saved=[x.copy() for x in (z,e,ten,two)]
start,events=pond.generate('train')
keep=np.isin(events[:,3,2],(64*60,128*60))
assert np.array_equal(e,events[keep,3])
assert np.array_equal(keep[::2],keep[1::2])
assert np.all(events[keep][::2,1,8]>0) and np.all(events[keep][1::2,1,8]==0)
prefix=start.copy()
for t in range(3):
    prefix=pond.advance(prefix,events[:,t],10)
close(z,prefix[keep])
for i in range(len(z)):
    close(two[i],propagate(z[i],np.delete(e[i],1),e[i,1]),1e-10)
bad=e.copy()
bad[1,2]=960
m=np.zeros((1,len(z)),int)
rejected(z,bad,m,model)
bad[:2,2]=960
rejected(z,bad,m,model)
bad=e.copy()
bad[1,4]+=.01
rejected(z,bad,m,model)
m[0,1]=1
rejected(z,e,m,model)
rejected(z,e,np.full_like(m,256),model)

step=e.copy()
step[:,2]/=8
tree={0:z}
for k in range(8):
    new={}
    for code,state in tree.items():
        new[code]=pond.advance(state,step,3600)
        new[code+(1<<k)]=model(state,step)
    tree=new
assert set(tree)==set(range(256))
for mask in (0,127,128,255,1,2,129,170,85):
    q=z.copy()
    for flag in reversed(f'{mask:08b}'):
        q=model(q,step) if flag=='1' else pond.advance(q,step,3600)
    close(q,tree[mask])
for keys in np.arange(256).reshape(-1,16):
    got=advance_batch(z,e,np.tile(keys[:,None],(1,len(z))),model)
    close(got,np.stack([tree[j] for j in keys]))

def smooth(x):
    t=np.clip(x,0,1)
    return 3*t*t-2*t*t*t
def quantize(x):
    return np.floor(255*x+.5)/255
def thickness(q):
    return np.maximum(0,-q[:,0])
def contrast(v):
    return v[::2]-v[1::2]
gate=smooth((quantize(smooth(thickness(ten)/1.25))-.04)/.90)
uv=np.array([((i+.5)/4,(j+.5)/4) for i in range(4) for j in range(4)])
weights=load_model()
def image(q,mode):
    f=quantize(.85*q[:,1]*smooth(thickness(q)/1.6))
    field=shade(np.tile(uv,(len(q),1)),np.repeat(f,16),100,np.repeat(gate,16),weights,mode)
    return contrast(field.reshape(len(q),16,4))
target=image(ten,'reference')
def independent(q):
    diff=image(q,'neural')-target
    ice=contrast(thickness(q))
    return np.column_stack((abs(ice-contrast(thickness(ten))),abs(ice-contrast(thickness(two))),
                            abs(diff[:,:,3]).mean(1),np.linalg.norm(diff[:,:,:3],axis=2).mean(1)))
truth=np.stack([independent(tree[i]) for i in range(256)])
scores=evaluate(z,e,model,ten,two)
close(scores,truth)
for item,copy in zip((z,e,ten,two),saved,strict=True):
    np.testing.assert_array_equal(item,copy)
with redirect_stdout(StringIO()) as buf:
    report(scores,e)
assert buf.getvalue()==(HERE/'commit.txt').read_text()
prior=(HERE/'results.txt').read_text().splitlines()
rows=iter(buf.getvalue().splitlines()[1:])
def count(values):
    return [sum(x< -1e-9 for x in values),sum(abs(x)<=1e-9 for x in values),sum(x>1e-9 for x in values)]
for label,n in [('64',32),('128',24),('pooled',56)]:
    mask=np.ones(56,bool) if n==56 else e[1::2,2]==60*int(label)
    assert mask.sum()==n
    for c,key in enumerate(('ice10','ice2','rough','normal')):
        line=next(rows).split()
        assert line[:3]==[label,str(n),key]
        costs=truth[:,mask,c]
        means=costs.sum(1)/n
        p,f,h,a=means[[0,128,127,255]]
        last=(costs[128:]-costs[:128]).mean(1)
        close(list(map(float,line[3:10])),[p,f,h,a,h-p,a-f,(a-h)-(f-p)])
        assert list(map(int,line[10:16]))==count(costs[255]-costs[128])+count(last)
        close(list(map(float,line[16:])),[min(last),max(last)])
        if c<2:
            for method,actual in [('coarse',p),('learned',a)]:
                row,=[r.split() for r in prior if r.startswith(f'{label} {n} {method} ')]
                close(actual,float(row[5+2*c]),1e-9)
assert next(rows,None) is None
