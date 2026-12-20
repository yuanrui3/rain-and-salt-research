"""Real-arithmetic response bounds. Weights are interpreted as exact rationals."""
from fractions import Fraction as F

R2 = 2*F(21,100)**2
RANGE2 = {'normal':4*R2/(1+R2),'roughness':F(66,100)**2}
GAPS = (F(1,1024),F(1,64),F(1,8),F(1,2))


def bounds(matrix):
    """Magnitude bounds on h^T A g for independent entries of h and g in [0,1]."""
    total = abs(sum(sum(row) for row in matrix))
    rows = sum(abs(sum(row)) for row in matrix)
    cols = sum(abs(sum(col)) for col in zip(*matrix,strict=True))
    absolute = sum(sum(map(abs,row)) for row in matrix)
    centered = F(total+rows+cols+absolute,4)
    assert 0<=centered<=absolute
    return absolute,centered


def coefficients(weights):
    """For each output return two bounds on the derivative of its raw correction."""
    start = [2*F(float(w)) for w in weights['w1'][-1]]
    middle = [[F(float(v)) for v in row] for row in weights['w2']]
    def for_output(last):
        end = [F(float(w)) for w in last]
        a = [[x*y*z for y,z in zip(row,end,strict=True)]
             for x,row in zip(start,middle,strict=True)]
        return bounds(a)
    return tuple(for_output(last) for last in weights['w3'].T)


def analytic2():
    slope = F('1.2')*(F('1.38')+F('1.46')*F('1.8')*F(2,5))
    roughness = F('.90')+F('.68')*F('1.8')
    return {'normal':(F('.14')*slope)**2,
            'roughness':(F('.42')+F('.16')*roughness)**2}


def neural2(limits):
    x,y,r = (F(3,2)+v for v in limits)
    return {'normal':F('.14')**2*(x*x+y*y),
            'roughness':(F('.42')+F('.16')*r)**2}
