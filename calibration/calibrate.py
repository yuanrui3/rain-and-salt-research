"""Conservative instrument checks on reference-only group summaries."""
import math
from dataclasses import dataclass

UNITS = {'z':'m', 'pixel':'px', 'state':'mm', 'normal':'deg',
         'rough':'unit', 'light':'linear'}
SIGNED = {'z','state','rough','light'}
AXES = ('family','surface','path')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def scalar(x):
    require(type(x) in (float,int) and math.isfinite(x), 'invalid scalar')
    return x


def name(x):
    require(type(x) is str and x.strip() == x and bool(x),'invalid ID')
    return x


def identities(row):
    return tuple(name(row[k]) for k in AXES)


def matches(obj, keys):
    require(type(obj) is dict and set(obj)==set(keys),'missing or extra field')


@dataclass(frozen=True)
class Calibration:
    setting: str
    reserved: tuple
    values: tuple


def calibrate(setting,spec,fit,verify):
    name(setting)
    matches(spec,UNITS)
    reserved=[set() for _ in AXES]
    for groups in (fit,verify):
        require(len(groups)>=3,'fewer than three groups')
        for row in groups:
            matches(row,(*AXES,'setting','observations'))
            require(row['setting']==setting,'setting mismatch')
            for used,identifier in zip(reserved,identities(row)):
                require(identifier not in used,'non-independent sources')
                used.add(identifier)
            matches(row['observations'],UNITS)
    values=[]
    for key,unit in UNITS.items():
        req=spec[key]
        matches(req,('unit','rounding','challenge'))
        require(req['unit']==unit,'incorrect unit')
        rounding=scalar(req['rounding'])
        challenge=scalar(req['challenge'])
        require(min(rounding,challenge)>0,'nonpositive scale')
        nulls=[]
        checks=[]
        missing=False
        for group in fit:
            reading=group['observations'][key]
            if reading is None:
                missing=True
                continue
            null=scalar(reading)
            require(null>=0,'negative magnitude')
            nulls.append(null)
        for group in verify:
            triple=group['observations'][key]
            if triple is None:
                missing=True
                continue
            matches(triple,('null','positive','negative') if key in SIGNED
                    else ('null','positive'))
            if any(v is None for v in triple.values()):
                missing=True
                continue
            null=scalar(triple['null'])
            require(null>=0,'negative magnitude')
            pos=scalar(triple['positive'])
            neg=scalar(triple['negative']) if key in SIGNED else None
            checks.append((null,pos,neg))
        if missing:
            values.append((key,None,'missing'))
            continue
        bound=scalar(max(nulls)+rounding)
        faults=[]
        if challenge<=bound:
            faults.append('challenge too small')
        if any(n>bound for n,p,m in checks):
            faults.append('unstable null')
        if any(p<=bound or (m is not None and m>=-bound) for n,p,m in checks):
            faults.append('unresolved response')
        values.append((key,bound,', '.join(faults) or 'verified'))
    return Calibration(setting,tuple(frozenset(s) for s in reserved),tuple(values))


def eligible(cal,ref):
    """Call only after source/branch invariants and terminal matching are checked."""
    matches(ref,(*AXES,'setting','same_surface','clipped','support','residual'))
    require(ref['setting']==cal.setting,'unseen configuration')
    for used,key in zip(cal.reserved,identities(ref)):
        require(key not in used,'evaluation overlaps calibration')
    for k in ('same_surface','clipped'):
        require(type(ref[k]) is bool,'invalid flag')
    s=ref['support']
    require(type(s) is tuple and len(s)==2 and all(0<=scalar(v)<=1 for v in s),'support')
    r=ref['residual']
    matches(r,UNITS)
    for k,v in r.items():
        if v is not None:
            scalar(v)
            if k in ('pixel','normal'):
                require(v>=0,'negative magnitude')
    bounds={k:b for k,b,status in cal.values if status=='verified'}
    def passes(key,geometry=False):
        if key not in bounds or r[key] is None:
            return 'unavailable'
        x=abs(r[key])
        if geometry:
            return 'matched' if x<=bounds[key] else 'mismatch'
        return 'resolved' if x>bounds[key] else 'below bound'
    result={'state':passes('state'),'z':passes('z',True),'pixel':passes('pixel',True)}
    if result['state']=='resolved':
        result['direction']='increase' if r['state']>0 else 'decrease'
    if not ref['same_surface'] or result['z']!='matched' or result['pixel']!='matched':
        route='unobservable'
    elif max(s)==0:
        route='leakage'
    elif min(s)==0:
        route='boundary'
    else:
        route='shared'
    result['route']=route
    for k in ('normal','rough'):
        result[k]=passes(k) if route=='shared' else 'separate endpoint'
    result['light']=('unavailable' if route=='unobservable' or ref['clipped']
                     else passes('light'))
    result['joint']=(result['state']=='resolved' and result['light']=='resolved'
                     and route=='shared' and any(result[k]=='resolved' for k in ('normal','rough')))
    return result
