"""Audit the published permutations by enumerating the signed cells they visit."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from calibrate import controls
from test_fields import exact


def check(text,fields,n):
    lines = text.splitlines()
    if (len(lines)!=21 or lines[0]!='iid event low high' or
            lines[12]!='event n family direction low high columns_zero_based'):
        raise ValueError('unexpected report')
    limits = {}
    for line in lines[4:12]:
        fields_row = line.split()
        if fields_row[2]==str(n):
            _,name,_,family,l,L,u,U,*_ = fields_row
            limits[name,family,'low'] = Q(L)
            limits[name,family,'high'] = Q(u)
    if len(limits)!=8:
        raise ValueError('missing bounds')
    grids = {name:exact(fields,n,side) for name,side in [('neural',-1),('table',1)]}
    for row in lines[13:]:
        name,size,family,mode,a,b,cols = row.split()
        key = (name,family,mode)
        if (key not in limits or name not in grids or size!=str(n)
                or family not in ('any','fair_signs') or mode not in ('low','high')):
            raise ValueError('unknown or duplicate selection')
        perm = list(map(int,cols.split(',')))
        size = n if family=='fair_signs' else 2*n
        if sorted(perm)!=list(range(size)):
            raise ValueError('bad permutation')
        cells = []
        for i,j in enumerate(perm):
            if family=='any':
                cells.append((i,j))
            else:
                # Reflect signed half-bin centers about zero to get four
                # distinct full-grid coordinates per magnitude assignment.
                for sx,sy in product((-1,1),repeat=2):
                    cells.append((n+sx*(2*i+1)//2, n+sy*(2*j+1)//2))
        repeats = len(cells)//(2*n)
        for indices in zip(*cells):
            if sorted(indices)!=sorted(list(range(2*n))*repeats):
                raise ArithmeticError('nonuniform marginal')
        if family=='fair_signs' and sum((2*i+1-2*n)*(2*j+1-2*n) for i,j in cells):
            raise ArithmeticError('nonzero covariance')
        values = tuple(Q(sum(g[i][j] for i,j in cells),len(cells)) for g in grids[name])
        if values!=(Q(a),Q(b)) or values[int(mode=='low')]!=limits.pop(key):
            raise ArithmeticError('bad witness band')
    if limits:
        raise ArithmeticError('missing assignment')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    fields,_,_ = controls()
    check(Path(__file__).with_name('results.txt').read_text('ascii'),fields,128)
    print('PASS independent event grid, eight assignments, both marginals and fair-sign covariance')
