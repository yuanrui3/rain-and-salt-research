"""Reference-first material control for constructed locked heater records."""
from dataclasses import dataclass
from math import atan2,degrees,dist,hypot
from pair import reference,appearance,unit,digest,matches,scalar,require
from calibrate import name


@dataclass(frozen=True)
class Clear:
    key: str
    branch: int
    binding: str
    normal: tuple
    rough: float


@dataclass(frozen=True)
class Plan:
    controls: tuple
    normal_bound: float
    rough_bound: float


def freeze(off,on,slot,calibration,frame,shader):
    name(frame)
    name(shader)
    bounds={}
    for key,b,status in calibration.values:
        if key in ('z','pixel','normal','rough'):
            require(key not in bounds and status=='verified' and scalar(b)>0,'unverified channel')
            bounds[key]=b
    require(set(bounds)=={'z','pixel','normal','rough'},'missing bounds')
    targets,_=reference(off,on,slot,calibration)
    context=digest([off,on,slot,frame,shader,calibration.setting,bounds])
    controls=[]
    for t in targets:
        if t.route=='unobservable':
            continue
        for j,arm in enumerate((off,on)):
            if t.support[j]!=0:
                continue
            data=arm['signals'][t.key]
            n,r,_=appearance(data)
            require(not data['clipped'],'clipped clear reference')
            token=digest([context,t.key,j])
            controls.append(Clear(t.key,j,token,tuple(n),r))
    return Plan(tuple(controls),bounds['normal'],bounds['rough'])


def deviation(value,point,stage):
    matches(value,('normal','rough','origin'))
    require(value['origin']==digest([point.binding,stage]),'wrong buffer origin')
    n=unit(value['normal'])
    r=scalar(value['rough'])
    require(0<=r<=1,'roughness range')
    # Normalize accepted vectors before the half-angle calculation.
    a=tuple(x/hypot(*n) for x in n)
    b=tuple(x/hypot(*point.normal) for x in point.normal)
    angle=degrees(2*atan2(dist(a,b),hypot(*(x+y for x,y in zip(a,b,strict=True)))))
    return angle,abs(r-point.rough)


def score(plan,rows):
    require(type(rows) is list,'expected a row list')
    received={}
    for row in rows:
        matches(row,('key','branch','binding','raw','delivered'))
        require(type(row['branch']) is int and row['branch'] in (0,1),'branch')
        key=name(row['key']),row['branch']
        require(key not in received,'duplicate row')
        received[key]=row
    require(set(received)=={(p.key,p.branch) for p in plan.controls},'endpoint mismatch')
    if not received:
        return None
    result={}
    for p in plan.controls:
        key=p.key,p.branch
        row=received[key]
        require(row['binding']==p.binding,'reference mismatch')
        result[key]=tuple(deviation(row[s],p,s) for s in ('raw','delivered'))
    report={}
    for j,(field,bound) in enumerate([('normal',plan.normal_bound),('rough',plan.rough_bound)]):
        raw={k for k,v in result.items() if v[0][j]>bound}
        delivered={k for k,v in result.items() if v[1][j]>bound}
        report[field]=dict(raw=len(raw),delivered=len(delivered),
                           suppressed=sorted(raw-delivered),introduced=sorted(delivered-raw),
                           persistent=sorted(raw & delivered),neither=sorted(result.keys()-(raw|delivered)))
    return result,report
