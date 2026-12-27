"""Independent scalar rendering, tested on both sides of every reported crossing."""
from test_patch_drift import inputs,load_model,response,scalar,np
from clip_region import run


def alternate():
    g,c,arms = inputs()
    model = load_model()
    u = scalar(model,'neural',100)
    ref = response(scalar(model,'reference',100),c,g,'float')[...,9:17]
    gate = np.tile(g.reshape(-1,2),(1,2)).ravel()
    return ref,[response(u,arms[k],gate,'float')[...,9:17] for k in ('both','main')]


def difference(g,ref,arms):
    scores = []
    for arm in arms:
        err = np.minimum(arm,1/g)-np.tile(np.minimum(ref,1/g),(1,2,1,1))
        e,f,a,b = err.transpose(1,0,2,3)
        matched = np.mean((e-f)**2+(a-b)**2)/2
        crossed = np.mean((e-b)**2+(a-f)**2)/2
        scores.append(np.array([matched,(matched+crossed)/2,crossed]))
    return scores[0]-scores[1]


def verify(groups):
    assert list(map(len,groups))==[1,11,8]
    ref,arms = alternate()
    for j,roots in enumerate(groups):
        sign = (-1,-1,1)[j]
        last = 1/16
        for l,r,kind in roots:
            assert kind=='cross'
            a,b = float(l)-2e-6,float(r)+2e-6
            assert last<a<b<64
            for g in ((last+a)/2,a):
                assert sign*difference(g,ref,arms)[j]>0
            sign = -sign
            assert sign*difference(b,ref,arms)[j]>0
            last = b
        assert sign==1 and difference(64,ref,arms)[j]>0


if __name__=='__main__':
    verify(run())
