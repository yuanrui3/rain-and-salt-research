import numpy as np
from defrost_light import directions,radicals,evaluate,compare,close,LABELS


def test():
    close(directions(),radicals())
    close(np.linalg.norm(radicals(),axis=1),1)
    assert len(set(LABELS))==9
    z = np.array([0.,0.,1.])
    ref = np.broadcast_to(z,(2,3,2,2,3)).copy()
    pred = ref.copy()
    pred[:,:,0,1] = [4/5,0.,3/5]
    pred[:,:,1,0] = [0.,-4/5,3/5]
    first = evaluate(pred,ref)
    compare(first,evaluate(pred,ref,True))
    clipped,signed,normal,neg,other,near,nearref = first
    close(normal,.8)
    close(clipped[:,0],.16)
    close(signed[0,1:5],[.08,.08,.72,.08])
    close(clipped[0,1:5],[.08,.08,.5,.08])
    close(clipped[1,1:5],[.08,.5,.08,.08])
    close(neg,[0,0,6,6,0,0,6,6,0])
    for n in (other,near,nearref):
        close(n,0)
    # A constant tilt error across actions cancels.
    pred[:] = [1.,0.,0.]
    fixed = evaluate(pred,ref)
    close(fixed[0],0)
    close(fixed[5][0],24)
    mutated = list(fixed)
    mutated[3] = fixed[3]+1
    try:
        compare(fixed,mutated)
    except AssertionError:
        pass
    else:
        raise AssertionError('accepted a changed count')
    for bad in (ref[:1],ref*0,ref*np.nan,-ref,ref[...,0,:]):
        try:
            evaluate(bad,ref)
        except (ValueError,AssertionError):
            continue
        raise AssertionError('accepted invalid normals')
    rng = np.random.default_rng(2512)
    def unit():
        x = rng.normal(size=(23,6,2,2,3))
        x[...,2] = abs(x[...,2])
        return x/np.linalg.norm(x,axis=-1,keepdims=True)
    a,b = unit(),unit()
    compare(evaluate(a,b),evaluate(a,b,True))
    print('PASS nine directions, clamp, moments, action cancellation, grazing counts and invalid arrays')


if __name__=='__main__':
    test()
