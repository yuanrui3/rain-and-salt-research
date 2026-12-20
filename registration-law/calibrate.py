"""Check the archived joint areas and bound sensitivity to dependence exactly."""
from fractions import Fraction as Q
from pathlib import Path
import sys

from cells import envelopes, reflected, solve
from assignment import minimum

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent/'shared-shift'
EVENTS = (('neural',-1,'----'),('table',1,'++++'))
FAMILIES = ('any','fair_signs')
CUT = Q(1,10)


def controls():
    # Use the original two corner constructions, site and time controls,
    # recursive area routine and independent vertical strip check.
    sys.path.insert(0,str(ORIGINAL))
    try:
        import study
        from area import ranges
        if Path(study.__file__).resolve()!=ORIGINAL/'study.py':
            raise RuntimeError('wrong study module')
        fields = study.active_fields()
        archived = (ORIGINAL/'results.txt').read_text(encoding='ascii')
        if study.report(fields)!=archived:
            raise ArithmeticError('original areas changed')
    finally:
        del sys.path[0]
    def sweep(depth):
        counts = ranges(study.area(fields,depth),(0,1,2,3))
        return {word:tuple(Q(x,4**(depth+1)) for x in counts[word])
                for _,_,word in EVENTS}
    return fields, baseline(archived), sweep


def baseline(archived):
    saved = {}
    for line in archived.splitlines():
        items = line.split()
        if items[:2]==['12','both_times'] and items[2] in ('----','++++'):
            _,_,word,a,b,n,_,_,_ = items
            if word in saved or int(n)!=4**13 or not 0<=int(a)<=int(b)<=int(n):
                raise ValueError('bad baseline')
            saved[word] = Q(int(a),int(n)),Q(int(b),int(n))
    if len(saved)!=2:
        raise ValueError('incomplete baseline')
    return saved


def contains(wide,narrow):
    return 0<=wide[0]<=narrow[0]<=narrow[1]<=wide[1]<=1


def difference(iid, extrema):
    (l,L),(u,U) = extrema
    a,b = iid
    if not (0<=a<=b<=1 and 0<=l<=L<=1 and 0<=u<=U<=1 and l<=b and U>=a
            and l<=u and L<=U):
        raise ValueError('impossible enclosure')
    down = max(0,a-L), b-l
    up = max(0,u-b), U-a
    absolute = tuple(map(max,down,up))
    decision = ('certified' if absolute[0]>=CUT else
                'excluded' if absolute[1]<CUT else 'unresolved')
    return (*down,*up,*absolute,decision)


def witness(low,high,family,bounds):
    # Among cell permutations, minimize the upper envelope and maximize
    # the lower one. Evaluate both bounds again on the chosen permutation.
    scale = 1
    if family=='fair_signs':
        low,high = reflected(low),reflected(high)
        scale = 4
    elif family!='any':
        raise ValueError('unknown family')
    m = len(low)
    opposite = [[scale-v for v in row] for row in low]
    for mode,cost,expected in (('low',high,bounds[0][1]), ('high',opposite,bounds[1][0])):
        _,indices,_,_ = minimum(cost)
        band = tuple(Q(sum(grid[i][j] for i,j in enumerate(indices)),m*scale)
                     for grid in (low,high))
        if (mode=='low' and band[1]!=expected) or (mode=='high' and band[0]!=expected):
            raise ArithmeticError('assignment mismatch')
        if not contains((bounds[0][0],bounds[1][1]),band):
            raise ArithmeticError('witness outside bounds')
        yield mode,band,indices


def summarize(fields, iid, sweep, depths=(6,7)):
    if len(fields)!=4:
        raise ValueError('expected both channels and times')
    lines = ['iid event low high']
    choices = ['event n family direction low high columns_zero_based']
    for name,_,word in EVENTS:
        lines.append(' '.join(map(str,('iid',name,*iid[word]))))
    lines.append('bounds event n family inf_lo inf_hi sup_lo sup_hi down_lo down_hi up_lo up_hi abs_lo abs_hi decision')
    prev = {}
    for depth in depths:
        n = 2**depth
        area = sweep(depth)
        for name,side,word in EVENTS:
            low,high = envelopes(fields,n,side)
            unrestricted, reflected_law, independent = solve(low,high)
            if independent!=area[word] or not contains(independent,iid[word]):
                raise ArithmeticError('area check failed')
            if name in prev and not contains(prev[name],independent):
                raise ArithmeticError('independent bounds widened')
            prev[name] = independent
            for family,ext in zip(FAMILIES,(unrestricted,reflected_law),strict=True):
                key = name,family
                if key in prev and not all(contains(p,q) for p,q in zip(prev[key],ext)):
                    raise ArithmeticError('assignment bounds widened')
                prev[key] = ext
                values = (*ext[0],*ext[1],*difference(iid[word],ext))
                lines.append(' '.join(map(str,('bounds',name,n,family,*values))))
                if depth==depths[-1]:
                    for mode,band,indices in witness(low,high,family,ext):
                        choices.append(' '.join(map(str,(name,n,family,mode,*band,
                                                         ','.join(map(str,indices))))))
    return '\n'.join(lines), '\n'.join(choices)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    if len(sys.argv)!=1:
        raise SystemExit('No arguments expected')
    summary,choices = summarize(*controls())
    print(summary)
    print(choices)
