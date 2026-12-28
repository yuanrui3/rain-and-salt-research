"""Score intermediate states of the original synthetic footprint."""
from hashlib import sha256
from pathlib import Path
from replay import replay,shade,XY,np

HERE=Path(__file__).resolve().parent
PLAN='d4ad0480ebdb58ed90060eff41ec583f72482aac2578d07ed1e60ec1383b686d'
TIMES=(10,11,12,13,13.5,14,16)
SITES=tuple((x,y) for x in range(-8,9) for y in range(-6,7))

def endpoint(t,n,contact,first):
    z,stored=replay(first,contact,t,n)
    assert stored==(contact and t<16)
    assert tuple(map(tuple,XY))==SITES
    return ((t,n,contact),first,SITES,z)

def score(left,right):
    key,order,ids,a=left
    other,opposite,sites,b=right
    if key!=other or order or not opposite or ids!=SITES or sites!=ids or a.shape!=b.shape or a.shape!=(221,):
        raise ValueError('Incompatible group, order or anchors')
    p,q=a>0,b>0
    shared=p&q
    delta=b-a
    mass=abs(delta).sum()
    rough=normal=None
    if shared.any():
        change=(shade(b,q)-shade(a,p))[shared]
        rough=abs(change[:,3]).mean()
        normal=np.linalg.norm(change[:,:3],axis=1).mean()
    return (delta.mean(),int((delta!=0).sum()),int(shared.sum()),int((q&~p).sum()),
            int((p&~q).sum()),int((~p&~q).sum()),int((delta[shared]!=0).sum()),
            rough,normal,abs(delta[~shared]).sum()/mass if mass else None)

def fmt(v):
    return 'NA' if v is None else str(v) if type(v) is int else f'{v:.8f}'

def main():
    assert __debug__ and sha256((HERE/'BoundaryPlan.md').read_bytes()).hexdigest()==PLAN
    print('seconds signed_mm changed shared wash_only stamp_only clear shared_changed rough normal excluded')
    for t in TIMES:
        for contact in (False,True):
            for n in (1,2,4,8):
                pair=[endpoint(t,n,contact,first) for first in (False,True)]
                values=score(*pair)
                if not contact:
                    assert values[1]==0
                if n==1:
                    base=pair
                    saved=values
                else:
                    assert saved==values
                    for ref,row in zip(base,pair,strict=True):
                        assert np.array_equal(ref[-1],row[-1])
        print(t,*map(fmt,saved))

if __name__=='__main__':
    main()
