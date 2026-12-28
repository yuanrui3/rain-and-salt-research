"""Scalar rendering in reverse site order and aggregate sign checks."""
from contextlib import redirect_stdout
from io import StringIO
from math import sin,cos,radians,exp,log,fsum
from lamp_cohort import HERE,ANGLES,LABELS,main,measure,render,np,NET,evaluate,inputs
from test_foot_boundary import oracle
from storm_scores import PROBES

angles=[(-65,0),(-43,0),(-27,0),(-8,0),(15,0),(25,0),(37,0),(50,0),(18,90),(38,-90),(65,47),(43,160)]
def ray(t,z):
    return sin(t)*cos(z),sin(t)*sin(z),cos(t)
rays=[(ray(radians(t),radians(z)),ray(radians(t)/2,radians(z))) for t,z in angles]
def light(row):
    x,y,z,r=map(float,row)
    power=2*(1-r*r)/(r*r)
    values=[]
    for (a,b,c),(d,e,f) in rays:
        incident=max(0.,fsum([a*x,b*y,c*z]))
        half=fsum([d*x,e*y,f*z])
        h=exp(log(half)*power) if half>0 else 0.
        values.append(incident*(.3+.5*h))
    return values+[fsum(values)/12]

grid=[(x,y) for x in range(8,-9,-1) for y in range(6,-7,-1)]
uv=[[(x+8.5)/17,(y+6.5)/13] for x,y in grid]
def frame(t,seed):
    out=[]
    masks=[]
    for branch in (0,1):
        doses=np.array([oracle(x,y,t,True,branch)/32 for x,y in grid])
        masks.append(doses>0)
        field=evaluate(uv,doses,seed,masks[-1],NET)
        actual=np.array(list(map(light,field)))
        assert np.max(abs(actual-render(doses[::-1],seed)[::-1]))<1e-12
        out.append(actual)
    return masks[0]&masks[1],abs(out[0]-out[1])

def check():
    assert __debug__ and angles==ANGLES
    for index,((lamp,_),(l,v)) in enumerate(zip(rays,inputs('Full')[0],strict=True)):
        assert max(abs(np.array(lamp)-l))<1e-12 and tuple(v)==(0,0,1)
        assert PROBES[str(index+1)]==slice(index,index+1)
    probes=[s.split()[5] for s in (HERE.parent/'area-average/storm.txt').read_text().splitlines()
            if s.startswith('score packed all main resolved ')]
    assert probes==['plane','outside']+LABELS[:12]
    with redirect_stdout(StringIO()) as output:
        main()
    archive=(HERE/'lamp-cohort.txt').read_text()
    assert output.getvalue()==archive
    counts=np.zeros((13,8),int)
    for seed in range(201):
        old,x=frame(11,seed)
        keep,y=frame(12,seed)
        assert old.sum()==110 and keep.sum()==56
        for t in (14,16):
            mask,signal=frame(t,seed)
            assert not mask.any() and not signal.any()
        direct=measure(seed)
        for j in range(13):
            early=fsum(x[old,j])/110
            late=fsum(y[keep,j])/56
            aligned=fsum(x[keep,j])/56
            a,b=late-early,late-aligned
            c=(fsum(y[:,j])-fsum(x[:,j]))/221
            up=sum(int(z>1e-12) for z in y[keep,j]-x[keep,j])
            assert max(abs(direct[:,j]-[a,b,c,aligned-early,up]))<=1e-12
            p,q,r=[int(v>1e-12)-int(v< -1e-12) for v in [a,b,c]]
            counts[j]+=[p>0>q,p<0<q,p==0,q==0,p>0>q and up==0,r>0,r<0,r==0]
    for line,expected in zip(archive.splitlines()[1:14],counts,strict=True):
        assert list(map(int,line.split()[3:]))==list(expected)

if __name__=='__main__':
    check()
