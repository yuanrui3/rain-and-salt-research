"""Check optional one-sided actions by direct enumeration on small chains."""
from itertools import combinations_with_replacement


def reachable(row,n):
    queue = [row]
    seen = set(queue)
    for a in queue:
        for d in (-1,1):
            z = tuple(min(n,max(0,v+d)) for v in a)
            if z not in seen:
                seen.add(z)
                queue.append(z)
    return seen


def labels(n,d):
    return n+1+d*(2*n+1-d)//2


for n in range(9):
    maps = reachable(tuple(range(n+1)),n)
    def signature(a,b):
        return tuple(min(n,g[b]+change)-g[a] for g in maps for change in (0,1))
    for x,y in combinations_with_replacement(range(n+1),2):
        states = reachable((x,y),n)
        for pairs in (states,{(b,a) for a,b in states}):
            assert len({signature(a,b) for a,b in pairs})==len(pairs)==labels(n,y-x)
    assert len({min(n,a+1)-a for a in range(n+1)})==min(n+1,2)
for d,bits in ((1,9),(255,16)):
    count = labels(255,d)
    assert (count-1).bit_length()==bits
    assert (count-256).bit_length()==bits-1
print('Optional one-sided action checked in both orders through cap eight.')

# Equal starting inputs yield equal endpoints. Future common shifts and
# one-sided actions then allow a separate query of every map entry.
for n in range(9):
    maps = reachable(tuple(range(n+1)),n)
    signatures = {tuple(min(n,a+t+1)-min(n,a+t) for a in f for t in range(n+1))
                  for f in maps}
    assert len(signatures)==len(maps)==n+1+sum(i*i for i in range(1,n+1))
    equal = {(x,x) for x in range(n+1)}
    now = {min(n,b+1)-a for a,b in equal}
    later = {tuple(min(n,b+t+1)-min(n,a+t) for t in range(n+1)) for a,b in equal}
    assert len(now)==min(2,n+1) and len(later)==n+1

from pathlib import Path
from known_pair import classes
from contrast_window import count as terminal
from recovery_window import size

paper = (Path(__file__).resolve().parents[1]/'PAPER.md').read_text()
def check_row(name,counts):
    widths = [(v-1).bit_length() for v in counts]
    cells = ['1 bit' if w==1 else f'{w} bits' for w in widths]
    assert paper.count('| '+name+' | '+' | '.join(cells)+' |')==1

for d in (1,255):
    check_row(f'Known pair, initial gap {d}',(d+1,classes(255,d),labels(255,d)))
check_row('One record for all starting pairs',(terminal(255),size(255)-255,size(255)))
print('Checked both query timings, full maps and all published widths.')
