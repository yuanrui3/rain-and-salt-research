"""Fixed survey and transferred increments. All operations use exact fractions."""
from fractions import Fraction as Q
from itertools import product

from archive import CELLS

TEXTURES = ('L','LS','SL')
PREPS = ('R1','R2','R3')
TARGETS = (6,7,8)
RULES = ('library','keep4','apply4','keep_recent','apply_recent')


def means(grid, axis):
    if axis not in (0,1) or set(grid)!=set(CELLS):
        raise ValueError('incomplete input')
    out = {}
    for key,values in grid.items():
        if len(values)!=3 or len(set(values))!=3:
            raise ValueError('need three distinct pairs')
        if any(not isinstance(x,Q) or not isinstance(y,Q) or x<0 or y<1 for x,y in values):
            raise ValueError('invalid relief')
        out[key] = sum(v[axis] for v in values)/3
    return out


def transfer(donors, start, end, reading):
    if (end not in TARGETS or start not in (4,end-1) or len(donors)!=2
            or not isinstance(reading,Q)):
        raise ValueError('bad survey design')
    visits = range(start,end+1)
    if any(set(d)!=set(visits) or any(not isinstance(v,Q) for v in d.values()) for d in donors):
        raise ValueError('incomplete donors')
    profile = {t:(donors[0][t]+donors[1][t])/2 for t in visits}
    estimate = reading + profile[end]-profile[start]
    state = reading
    for t in range(start+1,end+1):
        state += profile[t]-profile[t-1]
    check = sum(reading + donor[end]-donor[start] for donor in donors)/2
    if state!=estimate or check!=estimate:
        raise ArithmeticError('inconsistent jump')
    return profile[end],reading,estimate


def forecasts(data, target, prep, t):
    if target not in TEXTURES or prep not in PREPS or t not in TARGETS:
        raise ValueError('unknown target')
    result = {}
    for s in (4,t-1):
        donors = [{j:data[other,prep,j] for j in range(s,t+1)}
                  for other in TEXTURES if other!=target]
        lib,kept,applied = transfer(donors,s,t,data[target,prep,s])
        if 'library' in result and result['library']!=lib:
            raise ArithmeticError('changing library')
        result['library'] = lib
        tag = '4' if s==4 else '_recent'
        result['keep'+tag] = kept
        result['apply'+tag] = applied
    return result


def checked(data):
    for key in product(TEXTURES,PREPS,TARGETS):
        texture,prep,t = key
        pred = forecasts(data,*key)
        if tuple(pred)!=RULES:
            raise ArithmeticError('rule order')
        # Deliberately change all target values except the one allowed
        # for the individual rule. Include the other preparations too.
        for s,tag in ((4,'4'),(t-1,'_recent')):
            edited = {k:v+(1000+k[2]) if (k[0]==texture and k[2]!=s or k[1]!=prep)
                      else v for k,v in data.items()}
            alt = forecasts(edited,*key)
            if any(alt[r]!=pred[r] for r in ('library','keep'+tag,'apply'+tag)):
                raise ArithmeticError('excluded input affected a prediction')
        yield key,pred
