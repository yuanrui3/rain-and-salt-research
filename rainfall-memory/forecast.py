"""Repeated-dose transfer. Reproduce the original aggregate before forecasting."""
from fractions import Fraction as Q
from pathlib import Path
import sys

from archive import read_archive
from report import analyze
from updates import TEXTURES, PREPS, TARGETS, RULES, checked, means


def partitions():
    yield 'all',lambda key:True
    for i,levels in enumerate((TEXTURES,PREPS,TARGETS)):
        for level in levels:
            group = str(level) if i!=2 else 'gap'+str(level-4)
            yield group,lambda key,j=i,value=level:key[j]==value


def direction(a,b):
    return 'better' if a<b else 'tie' if a==b else 'worse'


def raw_residuals(grid, axis, key):
    # Independent check on the measured triples. If S_i is the sum for
    # texture i, the residual of the donor mean is (sum S - 3 S_i)/6.
    texture,prep,t = key
    def cell(label,event):
        return sum(pair[axis] for pair in grid[label,prep,event])
    def residual(event):
        return (sum(cell(label,event) for label in TEXTURES)-3*cell(texture,event))/6
    return (residual(t), (cell(texture,4)-cell(texture,t))/3,
            residual(t)-residual(4), (cell(texture,t-1)-cell(texture,t))/3,
            residual(t)-residual(t-1))


def score(grid, axis):
    target = means(grid,axis)
    errors,invalid = {},{}
    for key,predicted in checked(target):
        delta = tuple(predicted[rule]-target[key] for rule in RULES)
        if delta!=raw_residuals(grid,axis,key):
            raise ArithmeticError('forecast mismatch')
        errors[key] = tuple(map(abs,delta))
        invalid[key] = tuple(predicted[r] < axis for r in RULES)
    if len(errors)!=27:
        raise ArithmeticError('missing forecast')
    return errors,invalid


def rows(grid):
    out = ['channel group n '+' '.join(RULES)+' vs_library vs_keep4',
           'below_range counts_in_rule_order',
           'recent_vs_early better tie worse']
    for axis,name in enumerate(('H','T')):
        errors,invalid = score(grid,axis)
        wins = {}
        for group,include in partitions():
            keys = [k for k in errors if include(k)]
            n = len(keys)
            if n!=(27 if group=='all' else 9):
                raise ArithmeticError('group size')
            losses = [sum(errors[k][j] for k in keys)/n for j in range(5)]
            flags = [direction(losses[2],losses[j]) for j in (0,1)]
            wins[group] = flags==['better','better']
            out.append(' '.join(map(str,(name,group,n,*losses,*flags))))
        count = [sum(values[j] for values in invalid.values()) for j in range(5)]
        changes = [direction(e[4],e[2]) for e in errors.values()]
        summary = [changes.count(sign) for sign in ('better','tie','worse')]
        out.append(' '.join(map(str,('below_range',name,*count))))
        out.append(' '.join(map(str,('recent_vs_early',name,*summary))))
        out.append(f'decision {name} pooled {int(wins["all"])} '
                   f'all_textures {int(all(wins[k] for k in TEXTURES))}')
    return '\n'.join(out)


def reproduce(n, grid):
    original,proof = analyze(n,grid)
    if original.splitlines()!=Path(__file__).with_name('results.txt').read_text('ascii').splitlines():
        raise ArithmeticError('earlier aggregate changed')
    return rows(grid)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Supply original CSV directory with assertions enabled')
    print(reproduce(*read_archive(Path(sys.argv[1]))))
