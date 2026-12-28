"""Unit-normal chord geometry at the matched material queries."""
from reader_action import HERE,sha256,TIMES,histories,shade,np

PLAN='fe7a1c94a1e4a60e563075f58c198d1da09f1665c13e8b856785821f92a9f49f'

def chord(u,v):
    return u*np.sqrt(np.maximum(0,1-(v/2)**2))+v*np.sqrt(np.maximum(0,1-(u/2)**2))

def norm(x):
    return np.linalg.norm(x,axis=-1)

def decompose(x):
    a,b,c=x
    raw=norm(a-b)+norm(b-c)-norm(a-c)
    size=norm(x)
    assert np.max(abs(size-1))<=1e-12
    a,b,c=x/size[...,None]
    u,v,w=norm(a-b),norm(b-c),norm(a-c)
    largest=chord(u,v)
    forced=u+v-largest
    extra=largest-w
    assert min(forced.min(),extra.min())>=-1e-12
    return u,v,forced,extra,abs(raw-(u+v-w))

def main():
    assert __debug__ and sha256((HERE/'ReaderSpherePlan.md').read_bytes()).hexdigest()==PLAN
    print('seconds two_chords gap minimum remainder fraction normalization_max')
    for t in TIMES:
        x=np.array([shade(q,q>0)[:,:3] for q in histories(t)[:3]])
        u,v,m,r,d=decompose(x)
        gap=m+r
        ratio=f'{m.sum()/gap.sum():.10f}' if gap.sum() else 'na'
        print(t,((u>0)&(v>0)).sum(),*(f'{q.mean():.14f}' for q in (gap,m,r)),ratio,f'{d.max():.3e}')

if __name__=='__main__':
    main()
