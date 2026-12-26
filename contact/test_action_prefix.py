"""Post hoc check of both misses using a direct reachable pair set."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scope'))
from material_bound import decode

def rounded(x):
    a,b = float(x).as_integer_ratio()
    return (8190*a+b)//(2*b)


lines = Path(__file__).with_name('ActionProbeResults.md').read_text().splitlines()
misses = [line for line in lines if line.count('|')==7
          and line.startswith(('| neural |','| analytic |','| base |'))
          and not line.endswith(' 0 |')]
assert misses==['| neural | 12 | 7 | 27 | 31 | 4 |',
                '| analytic | 12 | 7 | 44 | 87 | 43 |']
for mode,h in [('neural',31),('analytic',87)]:
    codes = list(map(rounded,decode(mode)[7]))
    diff = [y-x for x,y in zip(codes,codes[1:])]+[0]
    assert diff[:h+1]==[5]*(h+1) and diff[h+1]!=5
    pairs = {(0,1)}
    for length in range(h):
        assert all(diff[a]==diff[b] for a,b in pairs)
        pairs = {(max(0,min(255,a+d)),max(0,min(255,b+d)))
                 for a,b in pairs for d in (-1,1)}
    assert (h,h+1) in pairs and diff[h]!=diff[h+1]
    print(mode,'first separating increments',diff[h:h+2])
