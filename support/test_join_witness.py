"""Reconstruct by coordinate without importing assignment or scoring code."""
from pathlib import Path
import math
import sys
import numpy as np
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'footprint'))
import replay as f

def read_map(lines, keys):
    link = {i:i for i in keys}
    seen = set()
    for line in lines:
        x,y,u,v = map(int,line.split())
        i,j = (x,y),(u,v)
        if i not in keys or j not in keys or i in seen or abs(x-u)+abs(y-v)!=1:
            raise ValueError("invalid edge")
        link[i] = j
        seen.add(i)
    if set(link.values()) != keys:
        raise ValueError("not a permutation")
    return link

def scores(t):
    states = []
    for first in (False,True):
        heights = np.array([f.scalar(int(x),int(y),first,True,t) for x,y in f.XY])
        material = f.shade(heights, heights>0)
        states.append({tuple(p):(h, m) for p,h,m in zip(f.XY,heights,material,strict=True) if h>0})
    a,b = states
    def score(p):
        h,r = a[p]
        k,s = b[p]
        return abs(h-k),abs(r[3]-s[3]),math.dist(r[:3],s[:3])
    return {p:score(p) for p in a.keys() & b.keys()}

def check(a,b,link):
    for k in range(3):
        values = [b[link[p]][k]-a[p][k] for p in link]
        assert abs(math.fsum(values)-math.fsum(b[p][k]-a[p][k] for p in link))<1e-12
        yield (sum(int(v>1e-12) for v in values),sum(int(v< -1e-12) for v in values),
               sum(int(abs(v)<=1e-12) for v in values))

if not __debug__:
    raise SystemExit("Enable assertions")
a,b = scores(8),scores(10)
keys = a.keys() & b.keys()
assert len(keys)==110 and len(a)==149 and len(b)==110
lines = Path(__file__).with_name('join-witness.txt').read_text().splitlines()
moves = lines[6:]
link = read_map(moves,keys)
for bad in (moves[1:],moves+[moves[0]],['-5 -2 -5 0','-5 0 -5 -2']):
    try:
        read_map(bad,keys)
    except ValueError:
        continue
    raise AssertionError("accepted corrupt assignment")
assert list(check(a,b,read_map([],keys)))==[(0,0,110),(0,41,69),(22,19,69)]
counts = list(check(a,b,link))
assert counts==[(0,0,110),(21,20,69),(21,20,69)]
assert counts==[tuple(map(int,row.split()[1:])) for row in lines[2:5]]
remaining = set(keys)
cycles = []
while remaining:
    start = p = min(remaining)
    length = 0
    while p in remaining:
        remaining.remove(p)
        p = link[p]
        length += 1
    assert p==start
    if length>1:
        cycles.append(length)
assert sorted(cycles)==[2]*7+[4,4,6,10]
print('moved',len(moves),'cycles',*sorted(cycles))

def certify(link, maximize):
    # A directed arc i -> j gives i the late observation assigned to j.
    # The cost of a cycle is the change in objective from rotating that cycle.
    def score(i,q):
        return int(b[q][1]-a[i][1]>1e-12) if maximize else -int(a[i][1]-b[q][1]>1e-12)
    edges=[]
    for i in keys:
        for j in keys:
            q=link[j]
            if sum(abs(u-v) for u,v in zip(i,q))<=1 and abs(a[i][0]-b[q][0])<=1e-12:
                edges.append((i,j,score(i,q)-score(i,link[i])))
    distance=dict.fromkeys(keys,0)
    for _ in range(len(keys)):
        old=distance.copy()
        for i,j,w in edges:
            distance[j]=max(distance[j],old[i]+w)
        if distance==old:
            assert all(distance[j]-distance[i]>=w for i,j,w in edges)
            return len(edges),sum(score(i,link[i]) for i in keys),max(distance.values())
    raise ValueError("positive cycle")

for flag in (True,False):
    assert certify(link,flag)==(482,21 if flag else -20,1)
    try:
        certify({i:i for i in keys},flag)
    except ValueError:
        print('PASS identity has improving cycle')
    else:
        raise AssertionError('suboptimal identity accepted')
