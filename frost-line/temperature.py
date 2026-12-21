"""Equality of fractions at repeated reported temperature means within one file."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys
from geometry import solve
from check import check
from floor_fit import GRID, boxes
from measure import HERE, read


def lookup(rows,temp):
    groups = {}
    for row,t in zip(rows,temp,strict=True):
        groups.setdefault(t,[]).append(row)
    repeated = [v for v in groups.values() if len(v)>1]
    intersections = {}
    for t,group in groups.items():
        intersections[t] = [(max(a for a,b in col), min(b for a,b in col))
                            for col in zip(*group,strict=True)]
    conflicts = []
    for j in range(3):
        excluded = {t for t,v in intersections.items() if v[j][0]>v[j][1]}
        pairs = set()
        for i,k in combinations(range(len(rows)),2):
            if temp[i]==temp[k]:
                a,b = rows[i][j]
                c,d = rows[k][j]
                if a>d or b<c:
                    pairs.add(temp[i])
        assert pairs==excluded
        conflicts.append(len(pairs))
    free = not any(conflicts)
    joint = False
    if free:
        merged = list(intersections.values())
        points,cuts = solve(merged)
        joint = check(merged,points,cuts)
        if joint:
            mapping = dict(zip(intersections,points,strict=True))
            restored = [mapping[t] for t in temp]
            assert check(rows,restored,{})
            assert len(set(zip(temp,restored))) == len(groups)
    return (len(repeated),sum(map(len,repeated)),*conflicts,int(free),int(joint))


def run(source):
    prior = {s.split()[0]:int(s.split()[3]) for s in (HERE/'floors.txt').read_text().splitlines()[1:]
             if s.split()[1]=='floor'}
    print('file allowance groups visits conflict_450 conflict_550 conflict_750 separate joint')
    for line in (HERE/'inputs.txt').read_text().splitlines():
        digest,name = line.split()
        path = source/name
        data = read(path,digest)
        temps = [F(v.split()[1]) for v in path.read_text(encoding='latin1').splitlines()[1:]]
        for tag,e in [('first',F(prior[name],GRID)),('common',F(1,50))]:
            rows = boxes(data,'floor',e)
            result = lookup(rows,temps)
            assert lookup(rows[::-1],temps[::-1])==result
            print(name,tag,*result)


if __name__ == '__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Enable assertions and supply the six source files')
    run(Path(sys.argv[1]))
