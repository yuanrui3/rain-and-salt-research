"""Fixed film and weights across a deterministic sweep of material phase."""
from foot_boundary import endpoint,HERE,sha256,np
from replay import evaluate,NET,UV

PLAN='a572057564ea195684da08de98ffbbe2a1eaa3a7b24c94452980ae3c614742d3'

def main():
    assert __debug__ and sha256((HERE/'BoundaryPhasePlan.md').read_bytes()).hexdigest()==PLAN
    print('seed channel observed within up down tie')
    for seed in range(201):
        frames=[]
        for t in (11,12):
            a,b=[endpoint(t,4,True,f)[3] for f in (False,True)]
            d=evaluate(UV,a,seed,a>0,NET)-evaluate(UV,b,seed,b>0,NET)
            frames.append(((a>0)&(b>0),np.column_stack((abs(d[:,3]),np.linalg.norm(d[:,:3],axis=1)))))
        (old,x),(new,y)=frames
        assert old.sum()==110 and new.sum()==56 and not (new&~old).any()
        for j,name in enumerate(('rough','normal')):
            diff=y[new,j]-x[new,j]
            change=y[new,j].mean()-x[old,j].mean()
            up=(diff>1e-12).sum()
            down=(diff< -1e-12).sum()
            print(seed,name,f'{change:.16e}',f'{diff.mean():.16e}',up,down,len(diff)-up-down)

if __name__=='__main__':
    main()
