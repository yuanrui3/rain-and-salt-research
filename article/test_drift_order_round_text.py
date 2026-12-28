from pathlib import Path
from fractions import Fraction as F

here = Path(__file__).resolve().parent

def read(name):
    return (here/name).read_text()

rounding = read('DriftOrderRound.md')
cut = read('DriftOrderCut.md')
paper = read('ShortPaper.md')
records = read('drift-order-round.txt').splitlines()
sweep = read('drift-order-cut.txt').splitlines()
den = int(records[0].split()[-1])
assert str(den) in rounding

def number(x):
    return format(float(F(int(x),den)),'.6e')

for i,name in enumerate(['Roughness','Raw normal']):
    _,lo,down,near,up,hi,p,n,m,z,free,width,edges = records[i+2].split()
    assert f'| {name} | {number(lo)} | {number(near)} | {number(hi)} | {free} | {edges} |' in rounding
    assert int(width)==3 and int(n)==int(z)==0 and int(p)==16*(1-i) and int(m)==16*i
    _,count,a,_,b,_,half,upper,lower,negative,length = sweep[i+1].split()
    assert (half,upper,lower)==(near,up,down)
    assert int(a)>0 and negative==length=='0'
    assert f'| {name} | {count} | {number(a)} | {number(b)} | {negative} |' in cut
assert all(number(x) in cut for x in sweep[-1].split()[1:])
assert 'all 16 sites' in rounding and '18 disconnected components' in rounding
assert 'independent rounding choices' in paper and 'shared threshold' in paper
assert 'raw normals' in paper and 'roughness stays positive' in paper
