"""Order-constrained transversals for archived mean reflectance intervals."""
from fractions import Fraction as F
# The independent check enumerates index pairs rather than traversing edges.
from pathlib import Path
import sys

from geometry import solve
from check import check
from floor_fit import boxes, GRID
from measure import HERE, read


def separated(rows):
    return any(all(u[1]<v[0] for u,v in zip(a,b,strict=True)) for a in rows for b in rows)


def tests(n):
    for mode in ('up','down','temp_up','temp_down'):
        yield mode,None
    for mode in ('peak','valley'):
        for k in range(1,n-1):
            yield mode,k


def chains(temp, mode, turn):
    ids = list(range(len(temp)))
    if mode=='up':
        return [ids]
    if mode=='down':
        return [ids[::-1]]
    if mode in ('peak','valley'):
        sides = [ids[:turn+1],ids[turn:][::-1]]
        return sides if mode=='peak' else [s[::-1] for s in sides]
    assert mode in ('temp_up','temp_down')
    return [sorted(ids,key=temp.__getitem__,reverse=mode=='temp_down')]


def tighten(rows, temp, mode, turn):
    # Form directed edges, treating equal reported temperatures as ties.
    edges = []
    for seq in chains(temp,mode,turn):
        for i,j in zip(seq,seq[1:]):
            edges.append((i,j))
            if mode.startswith('temp') and temp[i]==temp[j]:
                edges.append((j,i))
    lo = [[v[0] for v in row] for row in rows]
    hi = [[v[1] for v in row] for row in rows]
    for _ in range(len(rows)+1):
        changed = False
        for i,j in edges:
            for col in range(3):
                if lo[i][col] > lo[j][col]:
                    lo[j][col] = lo[i][col]
                    changed = True
                if hi[j][col] < hi[i][col]:
                    hi[i][col] = hi[j][col]
                    changed = True
        if not changed:
            break
    else:
        raise AssertionError('propagation did not settle')
    return [list(zip(a,b,strict=True)) for a,b in zip(lo,hi,strict=True)],edges


def comparable(i,j,temp,mode,turn):
    if mode=='up':
        return i<=j
    if mode=='down':
        return i>=j
    if mode=='temp_up':
        return temp[i]<=temp[j]
    if mode=='temp_down':
        return temp[i]>=temp[j]
    if mode=='valley':
        i,j = j,i
    return i<=j<=turn or i>=j>=turn


def independent(rows,temp,mode,turn):
    # Direct enumeration, independent of the chain propagation.
    ids = range(len(rows))
    result = []
    for i in ids:
        past = [rows[j] for j in ids if comparable(j,i,temp,mode,turn)]
        future = [rows[j] for j in ids if comparable(i,j,temp,mode,turn)]
        result.append([(max(r[k][0] for r in past),min(r[k][1] for r in future))
                       for k in range(3)])
    return result


def decision(rows,temp,mode,turn):
    tightened,edges = tighten(rows,temp,mode,turn)
    assert tightened==independent(rows,temp,mode,turn)
    # Reversing visits swaps the monotone labels, preserving the two shapes.
    rev = {'up':'down','down':'up'}.get(mode,mode)
    t = None if turn is None else len(rows)-1-turn
    reverse,_ = tighten(rows[::-1],temp[::-1],rev,t)
    assert reverse[::-1]==tightened
    if any(lo>hi for row in tightened for lo,hi in row):
        return False,False
    # Lower endpoints witness feasibility in the separate-band comparison.
    assert all(all(a[0]<=b[0] for a,b in zip(tightened[i],tightened[j])) for i,j in edges)
    points,cuts = solve(tightened)
    if not check(tightened,points,cuts):
        return True,False
    # The strictly separated visits force the line to rise in all bands.
    left,right = min(points),max(points)
    assert all(a<b for a,b in zip(left,right))
    fractions = [max([F(0)]+[(lo-a)/(b-a) for (lo,hi),a,b in zip(row,left,right)])
                 for row in tightened]
    witness = [[a+u*(b-a) for a,b in zip(left,right)] for u in fractions]
    assert all(0<=u<=1 for u in fractions)
    assert check(rows,witness,{})
    assert all(fractions[i]<=fractions[j] for i,j in edges)
    return True,True


def evaluate(rows,temp):
    assert len(temp)==len(rows) and check(rows,*solve(rows))
    if not separated(rows):
        return None
    result = {}
    for test in tests(len(rows)):
        separate,joint = decision(rows,temp,*test)
        assert separate or not joint
        result[test] = (separate,joint)
    return result


def run(source):
    prior = {s.split()[0]:int(s.split()[3]) for s in (HERE/'floors.txt').read_text().splitlines()[1:]
             if s.split()[1]=='floor'}
    print('file allowance rows distinct_temp mode tested separate joint')
    for line in (HERE/'inputs.txt').read_text().splitlines():
        digest,name = line.split()
        path = source/name
        rows = read(path,digest)
        temp = [F(s.split()[1]) for s in path.read_text(encoding='latin1').splitlines()[1:]]
        previous = None
        assert F(prior[name],GRID)<F(1,50)
        for tag,e in [('first',F(prior[name],GRID)),('common',F(1,50))]:
            result = evaluate(boxes(rows,'floor',e),temp)
            prefix = (name,tag,len(rows),len(set(temp)))
            if result is None:
                print(*prefix,'unresolved')
                continue
            if previous is not None:
                for k,flags in previous.items():
                    assert all(not a or b for a,b in zip(flags,result[k]))
            for mode in ('up','down','peak','valley','temp_up','temp_down'):
                values = [v for (label,k),v in result.items() if label==mode]
                print(*prefix,mode,len(values),*map(sum,zip(*values)),flush=True)
            previous = result


if __name__ == '__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run with assertions and the directory of six text files')
    run(Path(sys.argv[1]))
