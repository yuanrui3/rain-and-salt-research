"""Matched one-action controls on a common fixed surface. Synthetic records only."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'observability'),str(HERE.parent/'calibration')]
import validate as view
import calibrate as cal
from calibrate import matches,require,scalar


def digest(x):
    return sha256(json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':')).encode()).hexdigest()


def fields(frame):
    points=sorted(frame['anchors'],key=lambda a:a['id'])
    state=[(v['id'],v['xyz_m'],v['heat_mm'],v['rime']) for v in points]
    mask=[(v['id'],v['film']) for v in points]
    return digest(state),digest(mask)


def timeline(h):
    matches(h,('initial','start_s','blocks','steps','heater','group'))
    require(re.fullmatch('[a-f0-9]{64}',h['initial']),'invalid start digest')
    require(type(h['start_s']) is int and h['start_s']>=0,'invalid start')
    matches(h['group'],(*cal.AXES,'setting'))
    cal.identities(h['group'])
    require(type(h['blocks']) is list and h['blocks'],'no weather')
    require(type(h['heater']) is list and type(h['steps']) is list,'invalid schedule')
    t=h['start_s']
    for block,steps,action in zip(h['blocks'],h['steps'],h['heater'],strict=True):
        matches(block,('seconds','air_C','wind','rain'))
        require(type(block['seconds']) is int and block['seconds']>0,'bad duration')
        scalar(block['air_C'])
        require(min(scalar(block['wind']),scalar(block['rain']))>=0,'bad forcing')
        require(type(steps) is list and all(type(s) is int and s>0 for s in steps)
                and sum(steps)==block['seconds'],'bad subdivision')
        require(type(action) is bool,'action flag')
        t+=block['seconds']
    return t


def branch(b):
    matches(b,('history','views','signals'))
    h,v=b['history'],b['views']
    t=timeline(h)
    require(v['mode']=='material','locked views required')
    result=view.compare(v)
    samples=[]
    for f in (v['left'],v['right']):
        require(f['time_s']==t and f['surface']==h['group']['surface'],'time or site')
        require(f['history']==digest(h),'unbound history')
        require((f['state'],f['mask'])==fields(f),'unbound terminal fields')
        samples.append({p['id']:p for p in f['anchors']})
    require(samples[0] and samples[0].keys()==samples[1].keys(),'incomplete anchor list')
    matches(b['signals'],samples[0].keys())
    return samples,set(result['eligible']+result['leakage_controls'])


def unit(x):
    v=view.vector(x,3)
    require(abs(math.hypot(*v)-1)<1e-10,'normal length')
    return v


def appearance(s):
    matches(s,('normal','rough','light','clipped'))
    require(type(s['clipped']) is bool and 0<=scalar(s['rough'])<=1,'invalid material')
    require(scalar(s['light'])>=0,'negative radiance')
    return unit(s['normal']),s['rough'],s['light']


def changes(a,b):
    return tuple(y-x for x,y in zip(a,b,strict=True))


def registration(branches,anchor):
    errors=[]
    for b,samples in branches:
        cam=view.camera(b['views']['left'])
        _,(fx,fy,cx,cy),origin,axes=cam
        for points in samples:
            p=points[anchor]
            delta=changes(origin,p['xyz_m'])
            x,y,z=(view.dot(axis,delta) for axis in axes)
            sample=p['sample']
            errors.append((sample['depth_m']-z,math.dist(sample['pixel'],(fx*x/z+cx,fy*y/z+cy))))
    return max((z for z,p in errors),key=abs),max(p for z,p in errors)


@dataclass(frozen=True)
class Target:
    key: str
    route: str
    joint: bool
    thickness: tuple
    support: tuple
    normal_change: tuple
    rough_change: float
    light_change: float


def reference(control,action,slot,calibration):
    left,l_ok=branch(control)
    right,r_ok=branch(action)
    a,b=control['history'],action['history']
    require(type(slot) is int and 0<=slot<len(a['blocks']),'action slot')
    require(all(a[k]==b[k] for k in a if k!='heater'),'different conditions')
    require(not a['heater'][slot] and b['heater'][slot]
            and [i for i,(x,y) in enumerate(zip(a['heater'],b['heater'],strict=True)) if x!=y]==[slot],
            'wrong action contrast')
    for side in ('left','right'):
        x,y=control['views'][side],action['views'][side]
        for k in ('build','surface','geometry','stage_mm','camera','light','exposure_ev','shader','time_s'):
            require(x[k]==y[k],'changed '+k)
    require(left[0].keys()==right[0].keys(),'different anchor set')
    targets=[]
    for key in sorted(left[0]):
        p,q=left[0][key],right[0][key]
        require(p['xyz_m']==q['xyz_m'],'anchor moved')
        support=(p['film'],q['film'])
        thickness=tuple(max(0.,-s['heat_mm']) for s in (p,q))
        raw=[v['signals'][key] for v in (control,action)]
        visible=key in l_ok and key in r_ok
        z,px=registration(((control,left),(action,right)),key) if visible else (None,None)
        if any(r is None for r in raw):
            normal=()
            angle=rough=light=None
            clipped=True
        else:
            (n0,r0,y0),(n1,r1,y1)=map(appearance,raw)
            normal=changes(n0,n1)
            angle=math.degrees(2.*math.asin(min(1.,math.hypot(*normal)/2.)))
            rough,light=r1-r0,y1-y0
            clipped=any(r['clipped'] for r in raw)
        residual=dict(z=z,pixel=px,state=thickness[1]-thickness[0],
                      normal=angle,rough=rough,light=light)
        row=dict(a['group'],support=support,residual=residual,same_surface=visible,clipped=clipped)
        mask=cal.eligible(calibration,row)
        targets.append(Target(key,mask['route'],mask['joint'],thickness,support,normal,rough,light))
    bounds={k:v for k,v,status in calibration.values if status=='verified'}
    return tuple(targets),bounds.get('state')


def score(frozen,candidate):
    targets,bound=frozen
    require(type(candidate) is dict and not candidate.keys()-{t.key for t in targets},'extra output')
    state_errors=[]
    state_missing=[]
    errors=[]
    missing=[]
    stale=[]
    directions=[]
    for t in targets:
        try:
            pair=candidate[t.key]
            require(type(pair) is list and len(pair)==2,'two states required')
            x,y=(scalar(v['raw']) for v in pair)
            require(min(x,y)>=0,'negative predicted state')
            state_errors.append(abs((y-x)-(t.thickness[1]-t.thickness[0])))
        except (ValueError,KeyError,TypeError,ArithmeticError):
            state_missing.append(t.key)
        if t.route=='unobservable':
            continue
        try:
            arms=candidate[t.key]
            require(type(arms) is list and len(arms)==2,'two predictions required')
            for arm in arms:
                matches(arm,('raw','masked','material'))
                require(min(scalar(arm['raw']),scalar(arm['masked']))>=0,'negative thickness')
            if t.joint:
                (n0,r0,y0),(n1,r1,y1)=[appearance(z['material']) for z in arms]
                require(not any(z['material']['clipped'] for z in arms),'clipped candidate')
                effect=arms[1]['raw']-arms[0]['raw']
                truth=t.thickness[1]-t.thickness[0]
                directions.append('lost' if abs(effect)<=bound else
                                  'correct' if effect*truth>0 else 'reversed')
                errors.append((abs(effect-truth),math.dist(t.normal_change,changes(n0,n1)),
                               abs(r1-r0-t.rough_change),abs(y1-y0-t.light_change)))
            if bound is not None:
                stale.extend((arms[i]['raw']>bound,arms[i]['masked']>bound)
                             for i,m in enumerate(t.support) if m==0 and t.thickness[i]==0)
        except (ValueError,KeyError,TypeError,ArithmeticError):
            missing.append(t.key)
    complete=not missing
    return dict(eligible=sum(t.joint for t in targets),scored=len(errors),missing=tuple(missing),
                state_missing=tuple(state_missing),
                state_mae=None if state_missing else math.fsum(state_errors)/len(targets),
                directions=tuple(directions),complete=complete,
                mae=tuple(math.fsum(col)/len(errors) for col in zip(*errors)) if complete and errors else None,
                clear=len(stale) if complete and bound is not None else None,
                stale=tuple(sum(col) for col in zip(*stale)) if complete and stale else None)
