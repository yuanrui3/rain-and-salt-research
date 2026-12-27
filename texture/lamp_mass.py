"""Total variation from a uniform categorical law to a linear loss boundary."""
from fractions import Fraction as F


def boundary(values,goal):
    if not values or any(type(v) not in (int,F) for v in (*values.values(),goal)):
        raise ValueError('expected nonempty exact gaps')
    unit = F(1,len(values))
    names = sorted(values,key=lambda k:(values[k],k))
    receiver = min(values,key=lambda k:(-values[k],k))
    p = dict.fromkeys(names,unit)
    need = goal-unit*sum(values.values())
    if need<=0:
        return F(0),p
    if values[receiver]<goal:
        return None
    for name in names:
        gain = values[receiver]-values[name]
        if gain<=0:
            break
        amount = min(unit,need/gain)
        p[name] -= amount
        p[receiver] += amount
        need -= amount*gain
        if need==0:
            return p[receiver]-unit,p
    raise ArithmeticError('reachable target missed')


LAMPS = ('Z','45+X','45+Y','45-X','45-Y','75+X','75+Y','75-X','75-Y')


def read(text):
    lines = text.splitlines()
    if not lines or lines[0].split()!='x y lamp full compact signed_full signed_compact neg_full neg_compact neg_ref near_full near_compact near_ref'.split():
        raise ValueError('unexpected lamp schema')
    table = {(x,y):{} for x in range(4) for y in range(4)}
    for line in lines[1:]:
        r = line.split()
        if len(r)!=13:
            raise ValueError('row width')
        key,k = (int(r[0]),int(r[1])),r[2]
        if key not in table or k not in LAMPS or k in table[key]:
            raise ValueError('lamp or origin')
        full,compact = map(F,r[3:5])
        if min(full,compact)<0:
            raise ValueError('negative loss')
        table[key][k] = compact-full
    if any(len(v)!=9 for v in table.values()):
        raise ValueError('missing lamp')
    return table
