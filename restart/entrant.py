"""Signed changes of a material contrast at fixed positions."""
from pathlib import Path
import math as m
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'lookup'))
import trial
import ice

SITES=[(x,y) for x in range(1,7) for y in range(5) if 4*x*x+9*y*y<=144]
FILM=(.125,.625,0.,.5)
EPS=1e-12

def independent(x,y,f,phase):
    h=dx=dy=0.
    for j,(a,b,w) in enumerate([(3.1,1.7,.44),(-1.9,5.7,-.32),(7.9,-2.3,.18),(6.4,8.2,.26)]):
        angle=m.tau*(a*(2*x+17)/34+b*(2*y+13)/26)+phase[j]
        c,s=m.cos(angle),m.sin(angle)
        if j==0: s0=s
        if j==2: c2=c
        h+=w*c
        dx+=a*w*s/m.hypot(a,b)
        dy+=b*w*s/m.hypot(a,b)
    q=m.tanh(3.2*h+1.8*f-.9)
    def clip(v):return min(1.5,max(-1.5,v))
    def slope(v):return .14*f*clip(v*(1.38-.73*q*q))
    a,b=slope(dx),slope(dy)
    l=m.hypot(a,b,1)
    return [a/l,b/l,1/l,.09+f*(.42+.16*clip(.68*q+.22*c2*s0))]

def sign(d):return np.where(d>EPS,1,np.where(d< -EPS,-1,0))
def norm(x):return np.linalg.norm(x,axis=-1)
def measure(raw):
    assert raw.shape==(4,19,4) and np.isfinite(raw).all()
    np.testing.assert_allclose(norm(raw[:,:,:3]),1,rtol=0,atol=EPS)
    assert np.all(raw[2]==np.array([0.,0.,1.,.09]))
    def pair(v):return norm(v[1::2]-v[::2])
    return np.stack([pair(raw[:,:,:3]),pair(raw[:,:,3:]),pair(raw[:,:,:2]/raw[:,:,2:3])])

def get():
    assert len(SITES)==19
    uv=(np.array(SITES)+[8.5,6.5])/[17,13]
    table=trial.fit(*trial.training())
    net=ice.load_model()
    fields={}
    for mode in ('reference','neural','frozen'):
        fields[mode]=np.array([ice.evaluate(uv,f,100,float(f>0),net,mode) for f in FILM])
    fields['table']=np.array([trial.lookup(uv,f,100,float(f>0),table) for f in FILM])
    phase=np.random.default_rng(100).uniform(0,m.tau,4)
    for j,f in enumerate(FILM):
        ref=[independent(x,y,f,phase) for x,y in SITES]
        np.testing.assert_allclose(ref,fields['reference'][j],rtol=0,atol=EPS)
        z=ice._features(uv,np.full(19,f),100)
        np.testing.assert_allclose(trial.table_response(z,table),trial.basis(z,table[0])@table[1],rtol=0,atol=EPS)
    return fields

def main():
    fields=get()
    stats={k:measure(v) for k,v in fields.items()}
    frozen=fields['frozen'][3]
    k=2*norm(frozen[:,:2])/frozen[:,2]
    for j,(a,b) in enumerate(((.125,.625),(0.,.5))):
        expected=2*np.sin((np.arctan(b*k)-np.arctan(a*k))/2)
        np.testing.assert_allclose(expected,stats['frozen'][0,j],rtol=0,atol=EPS)
    delta={k:v[:,1]-v[:,0] for k,v in stats.items()}
    assert np.all(sign(delta['frozen'][0])>=0) and not sign(delta['frozen'][1:]).any()
    assert sum(sign(delta['neural'][0])>0)==11 and np.all(sign(delta['neural'][1])<0)
    for name,rows in stats.items():
        matrix=np.zeros((3,3),int)
        np.add.at(matrix,(sign(delta[name][0])+1,sign(delta['reference'][0])+1),1)
        assert matrix.sum()==19
        ep=norm(fields[name][:,:,:3]-fields['reference'][:,:,:3]).mean()
        err=abs(delta[name][0]-delta['reference'][0]).mean()
        print(name,'endpoint and change MAE',f'{ep:.12f}',f'{err:.12f}','sign matrix',matrix.tolist())
        for i,label in enumerate(['normal','roughness','slope']):
            print(label,*(f'{v:.12f}' for v in rows[i].mean(1)),np.bincount(sign(delta[name][i])+1,minlength=3).tolist())
        print('normal/slope disagreements',sum(sign(delta[name][0])!=sign(delta[name][2])))
if __name__=='__main__':main()
