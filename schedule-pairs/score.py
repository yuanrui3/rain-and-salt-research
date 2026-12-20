"""Response error under three ways to pair two checkpoint schedules."""
from collections import Counter
from fractions import Fraction as Q

import numpy as np

from pair_audit import close, verify
from budget import crossing, sign
from inputs import ARMS, LAYOUT, ROOT, TOL, load, original_rows

# Each row is a wet and a dry predictor column. First two matched, last two opposite.
PAIRS = ((0,1),(2,3),(0,3),(2,1))
RULES = ('matched','opposite','independent')
OTHERS = ('main','scaled','coarse')


def score(p, ref):
    if (p.ndim != 4 or p.shape[1] != 4 or p.shape[-1] not in (1,3)
            or not p.shape[0] or not p.shape[2]
            or ref.shape != (len(p),2,*p.shape[2:])
            or any(a.dtype != np.float64 or not np.isfinite(a).all() for a in (p,ref))):
        raise ValueError('invalid storm arrays')
    delta = ref[:,0]-ref[:,1]
    contrasts = np.stack([p[:,w]-p[:,d] for w,d in PAIRS],axis=1)
    response = contrasts-delta[:,None]
    lengths = np.linalg.norm(response,axis=-1)
    cells = lengths.mean(axis=2)
    verify(p,ref,response,lengths,cells)

    # Keep individual signed contrasts through the site-level norm.
    for selection in (slice(0,2),slice(2,4),slice(0,4)):
        group = PAIRS[selection]
        counts = Counter(col for pair in group for col in pair)
        if counts != {i:len(group)//2 for i in range(4)}:
            raise ArithmeticError('branch frequencies')
        close(contrasts[:,selection].mean(axis=1),
              (p[:,0]+p[:,2]-p[:,1]-p[:,3])/2, 'mean prediction')
    modes = np.column_stack((cells[:,:2].mean(axis=1), cells[:,2:].mean(axis=1),
                             cells.mean(axis=1)))
    close(modes[:,2], modes[:,:2].mean(axis=1), 'independent mean')
    return cells, modes


def differences(lhs, rhs):
    if lhs.shape != rhs.shape or lhs.ndim != 2 or lhs.shape[1] != 3:
        raise ValueError('nonmatching methods')
    a,b = [tuple(Q(float(x))-Q(float(y)) for x,y in zip(u,v,strict=True))
           for u,v in zip(lhs.T[:2],rhs.T[:2],strict=True)]
    means = (sum(a)/len(a), sum(b)/len(b))
    effects = (*means,sum(means)/2)
    close(np.array(list(map(float,effects))), (lhs-rhs).mean(axis=0), 'exact means')
    return effects,crossing(a,b)


def replay(cells, indices):
    # Reselect actual cell pairs, without using the change formula or the
    # stored storm means. Record the means in binary64 before subtraction.
    chosen = set(indices)
    if len(chosen) != len(indices) or not chosen <= set(range(len(cells))):
        raise ValueError('invalid witness')
    total = Q(0)
    for i,row in enumerate(cells):
        j = 2 if i in chosen else 0
        total += Q(float((row[j]+row[j+1])/2))
    return total/len(cells)


def witness(lhs, rhs, selected, start, reversal):
    if selected is None:
        return 'no_preference' if not start else 'unreachable'
    value = replay(lhs, selected)-replay(rhs, selected)
    wanted = -start
    if sign(value)==start or (reversal and sign(value)!=wanted):
        raise ArithmeticError('witness did not cross')
    shorter = selected[:-1]
    earlier = sign(replay(lhs, shorter)-replay(rhs, shorter))
    if (reversal and earlier == wanted) or (not reversal and earlier != start):
        raise ArithmeticError('earlier crossing')
    return f'{len(selected)} {float(value):+.14f} ' + ','.join(map(str,selected))


def report():
    data, targets = load()
    old = original_rows((ROOT/'penalties'/'weather.txt').read_text(encoding='ascii'))
    lines = ['storms 164 sites 1 1 16 16', 'mean metric method '+' '.join(RULES)]
    gaps, checks = [], []
    for metric in LAYOUT:
        scores = {}
        for arm in ARMS:
            cells, modes = score(data[arm][metric], targets[metric])
            for time,values in zip(('early','late','average'),
                                   (cells[:,0],cells[:,1],modes[:,0]),strict=True):
                close(values.mean(), old[arm,time][metric], 'archived averages', TOL)
            if arm in ('step60','limit'):
                for col in (1,2):
                    close(modes[:,0], modes[:,col], 'aligned control')
            scores[arm] = cells, modes
            lines.append(f'mean {metric} {arm} '+' '.join(f'{v:.14f}' for v in modes.mean(axis=0)))
        base, first = scores['both']
        for other in OTHERS:
            alt, second = scores[other]
            gaps3,(initial,loss,reverse) = differences(first,second)
            if initial != sign(gaps3[0]):
                raise ArithmeticError('initial sign')
            names = {-1:'both', 1:other, 0:'tie'}
            label = f'{metric} {other}'
            gaps.append(f'difference {label} '+' '.join(f'{float(d):+.14f}' for d in gaps3)
                        +' '+' '.join(names[sign(v)] for v in gaps3))
            for outcome,idx in (('loss',loss),('reverse',reverse)):
                info = witness(base,alt,idx,initial,outcome=='reverse')
                checks.append(f'{outcome} {label} {info}')
    lines += ['difference metric comparator matched opposite independent winners_in_same_order']
    lines += gaps
    lines += ['event metric comparator count signed_gap zero_based_indices']
    lines += checks
    return '\n'.join(lines)


if __name__ == '__main__':
    print(report())
