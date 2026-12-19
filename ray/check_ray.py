"""Constructed axial depth, visibility and action-release controls."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'materials'))
from ice import evaluate, load_model

SCENES = ('clear','full','edge','strip')
RULES = ('nearest','same-id','certified')
OFFSETS = (.1,.35,.65,.9)
SLOPES = ((0,0),(.35,-.6),(-1.1,.2),(.8,1.3))
F = 320.
EPS = 1e-6


def pose(a,b,u,v):
    camera = np.array([-(.5+u)*4/F,-(.5+v)*4/F,0.])
    point = np.array([0.,0.,4.])
    principal = np.array([320.,240.])
    pixel = principal + F*(point-camera)[:2]/4
    np.testing.assert_allclose(pixel,[320.5+u,240.5+v],atol=1e-12,rtol=0)
    normal = np.cross([1.,0.,a],[0.,1.,b])
    ray = np.r_[(pixel-principal)/F,1.]
    exact = (point-camera)@normal/(ray@normal)
    np.testing.assert_allclose(camera+exact*ray,point,atol=1e-10,rtol=0)
    assert abs(exact-4)<1e-10 and np.linalg.norm(point-camera)>exact+EPS
    depths = np.empty((2,2))
    for x,y in product(range(2),repeat=2):
        depths[x,y] = (4+a*camera[0]+b*camera[1])/(1-(a*(x+.5)+b*(y+.5))/F)
    return exact,depths


def measure(a,b,u,v,scene):
    exact,z = pose(a,b,u,v)
    # Reference visibility tests the continuous projection. Pixel data use centres.
    visible = not (scene=='full' or (scene=='edge' and u<.5)
                   or (scene=='strip' and .05<=u<=.15))
    face = np.ones((2,2),dtype=bool)
    if scene=='full':
        face[:]=False
    elif scene=='edge':
        face[0,:]=False
    samples = np.where(face,z,2.)
    idx = (int(u>.5),int(v>.5))
    near = bool(face[idx] and abs(samples[idx]-exact)<=EPS)
    same = None
    if face.all():
        depth = 1./(np.array([1-u,u]) @ (1./samples) @ np.array([1-v,v]))
        assert abs(depth-exact)<1e-10
        same = bool(abs(depth-exact)<=EPS)
    elif not face.any():
        same = False
    certified = same if scene in ('clear','full') else None
    return visible,(near,same,certified)


def visibility():
    for a,b in ((0,0),(1,0)):
        for u,v in ((0,0),(.25,.25)):
            truth,(near,same,cert) = measure(a,b,u,v,'clear')
            assert truth and same and cert and near==(a==0 or u==0)
    print('scene rule visible hidden false-reject false-visible abstain-visible abstain-hidden')
    kept = []
    for scene in SCENES:
        stats = {r:Counter() for r in RULES}
        for (a,b),u,v in product(SLOPES,OFFSETS,OFFSETS):
            truth,out = measure(a,b,u,v,scene)
            if scene=='clear' and a==b==0:
                assert all(out)
            if scene in ('clear','full'):
                assert out[-1]==truth
            else:
                assert out[-1] is None
            for rule,pred in zip(RULES,out):
                stats[rule][truth,pred]+=1
        for rule,c in stats.items():
            vis = sum(n for (t,_),n in c.items() if t)
            assert sum(c.values())==64
            print(scene,rule,vis,64-vis,c[True,False],c[False,True],c[True,None],c[False,None])
            if scene=='clear':
                kept.append(c[True,True])
        if scene=='strip':
            assert stats['same-id'][False,True]>0
    return kept


def replay(action,end,parts,early=False):
    record,thaw = False,False
    events = []
    for j in range(parts):
        for t in (8,12,14) if not early else (8,9,12):
            if j*end < t*parts <= (j+1)*end:
                if t==12:
                    thaw=True
                elif not action:
                    continue
                else:
                    record = t==8
                events.append(t)
    return record,int(not (record or thaw)),events


def contact(kept):
    weights = load_model()
    def render(film,mask):
        return evaluate([[.31,.67]],.8*film,100,mask,weights)[0]
    clear = np.array([0.,0.,1.,.09])
    checks,stale,leaks = 0,0,0
    for end,parts in product((7,8,9,12,14,16),(1,2,4,8)):
        views = []
        for action in (False,True):
            record,film,events = replay(action,end,parts)
            truth = int(end<12 and (not action or end<8))
            assert record==(action and 8<=end<14) and film==truth
            assert events==[t for t in (8,12,14) if t<=end and (action or t==12)]
            checks+=1
            views.append(render(film,truth))
            np.testing.assert_array_equal(views[-1],render(truth,truth))
            if not truth:
                np.testing.assert_array_equal(views[-1],clear)
            if action and end==9:
                _,wrong,_ = replay(True,end,parts,True)
                stale += int(wrong!=truth)
                leaks += int(not np.array_equal(render(wrong,truth),clear))
        change = views[1]-views[0]
        if 8<=end<12:
            assert np.linalg.norm(change[:3])>1e-8 and abs(change[3])>1e-8
        else:
            assert not change.any()
    assert stale==4 and leaks==0
    print('action checks, early eviction errors, post-mask leaks:',checks,stale,leaks)
    print('9 s visible boundary contrasts of 64, nearest, same-id, certified:',*kept)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    contact(visibility())
