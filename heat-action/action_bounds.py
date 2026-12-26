"""What remains possible given four-endpoint and interaction MSE alone?"""
from decimal import Decimal as D
from itertools import product
from math import sqrt


def constant_target(E,I):
    """Return tight action MSE bounds for a single common unit target."""
    if not 0<=E<=4 or not 0<=I<=4*E*(4-E):
        raise ValueError('Incompatible with a common unit target')
    return I/4,E*(4-E)


def normals(E,I,A):
    """Construct four predictions with the same reference (0,0,1)."""
    low,high = constant_target(E,I)
    if not low<=A<=high:
        raise ValueError('Requested action MSE outside interval')
    z = 1-E/2
    h = sqrt((high-A)/4)
    if not A:
        return [(h,0,z)]*4
    x,y = sqrt(A-low),sqrt(low)
    out = []
    for dy in (y,-y):
        # A chord in the horizontal circle, with perpendicular midpoint.
        mx,my = -dy*h/sqrt(A),x*h/sqrt(A)
        for side in (-.5,.5):
            out.append((mx+side*x,my+side*dy,z))
    return out


def published(text):
    # Extract only the two published encodings from both normal comparisons.
    scores = {}
    for line in text.splitlines():
        fields = line.split()
        if len(fields)!=7 or fields[1]!='normal' or fields[3] not in ('full','offset'):
            continue
        step,_,tile,method = fields[:4]
        key = step,tile,method
        if key in scores:
            raise ValueError('Duplicate score')
        E,I,C = map(D,fields[4:])
        if abs(I-4*E-C)>D('1e-18'):
            raise ValueError('Inconsistent cross term')
        scores[key] = E,I,C
    tiles = [str(i) for i in range(72814,72822)]
    if set(scores)!=set(product(('2','10'),tiles+['mean'],('full','offset'))):
        raise ValueError('Unexpected rows')
    for step,method in product(('2','10'),('full','offset')):
        for j in range(3):
            mean = sum(scores[step,t,method][j] for t in tiles)/8
            if abs(mean-scores[step,'mean',method][j])>D('1e-18'):
                raise ValueError('Inconsistent mean')
    bounds = {key:constant_target(E,I) for key,(E,I,C) in scores.items() if key[1]!='mean'}
    return scores,max(v[0] for v in bounds.values()),min(v[1] for v in bounds.values())
