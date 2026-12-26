"""Per-site display radii with direct endpoint distances and angle control."""
from math import atan2,dist,hypot,isfinite,sin,sqrt
from geodesic import unit,normal,roughness

TOL = 1e-12


def verify_pair(a,b,channel):
    if not all(isfinite(x) for x in (*a,*b)):
        raise ValueError('Nonfinite components')
    if channel==0:
        if max(abs(hypot(*v)-1) for v in (a,b))>TOL:
            raise ValueError('Normals must have unit length')
        u,v = unit(a),unit(b)
        w,r = normal(a,b)
        angle = 2*atan2(sqrt(sum((x-y)**2 for x,y in zip(u,v,strict=True))),
                        sqrt(sum((x+y)**2 for x,y in zip(u,v,strict=True))))
        control = 2*sin(angle/4)
        left,right = dist(w,u),dist(w,v)
    elif channel==1:
        x, = a
        y, = b
        center,r = roughness(x,y)
        control = abs(x-y)/2
        left,right = abs(center-x),abs(center-y)
    else:
        raise ValueError('Unknown channel')
    if max(abs(r-x) for x in (control,left,right))>TOL:
        raise ArithmeticError('Endpoint errors do not match the geometric bound')
    return r,left,right


def checked_sites(fields,a,b,channel):
    # Each evaluator maps a symbol to its sixteen sites for one channel.
    primary,check = fields
    values = []
    for x,y,s,t in zip(primary[a],primary[b],check[a],check[b],strict=True):
        if max(abs(p-q) for v,w in ((x,s),(y,t)) for p,q in zip(v,w,strict=True))>TOL:
            raise ArithmeticError('Evaluators disagree on components')
        one = verify_pair(x,y,channel)
        two = verify_pair(s,t,channel)
        if max(abs(p-q) for p,q in zip(one,two,strict=True))>TOL:
            raise ArithmeticError('Evaluators disagree on errors')
        values.append(one)
    if len(values)!=16:
        raise ValueError('Expected sixteen registered sites')
    return tuple(values)
