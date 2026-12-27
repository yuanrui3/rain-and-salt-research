"""Right-handed rotations for MotionTransferPlan.md."""
import numpy as np

NAMES = ('x','diagonal','twist','loop','mixed')


def turn(axis,angle):
    x,y,z = axis/np.linalg.norm(axis)
    k = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    a = np.radians(angle)
    return np.eye(3)+np.sin(a)*k+(1-np.cos(a))*(k @ k)


def poses(name):
    assert name in NAMES
    for i in range(81):
        t = np.pi*i/40
        if i in (0,80):
            r = np.eye(3)
        elif name in NAMES[:3]:
            axis = {'x':[1,0,0],'diagonal':[1,1,0],'twist':[0,0,1]}[name]
            r = turn(axis,.25*min(i,80-i))
        else:
            r = turn([0,1,0],5*(1-np.cos(t))) @ turn([1,0,0],5*np.sin(t))
            if name=='mixed':
                r = turn([0,0,1],15*np.sin(t)) @ r
        assert abs(r.T @ r-np.eye(3)).max()<1e-12 and abs(np.linalg.det(r)-1)<1e-12
        yield r
