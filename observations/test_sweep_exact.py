"""Check exact replay independently against the two optimizers and archived input."""
from itertools import product
from fractions import Fraction as F
from sweep_replay import read, radius, dp, HERE
from sweep_capture import archive


def reject(raw):
    try:
        list(read(raw))
    except AssertionError:
        return
    raise AssertionError('modified archive accepted')


raw = (HERE/'sweep-costs.txt').read_bytes()
assert len(list(read(raw)))==12
reject(raw[:-1])
reject(raw.replace(b'byte main',b'byte other',1))
assert ('\n'.join(archive())+'\n').encode()==raw
assert radius(F(-1,7),F(1,7))==radius(F(1,7),F(1,7))==0
assert radius(F(0),F(1,7))==F(1,7)
for n in range(1,7):
    part = [[(7*i+11*j+i*j)%9-4 for j in range(4)] for i in range(n)]
    brute = {}
    for y in product(range(4),repeat=n):
        key = tuple(y.count(i) for i in range(4))
        if max(key)-min(key)<=1:
            brute.setdefault(key,[]).append(sum(part[i][j] for i,j in enumerate(y)))
    assert dp(part)=={k:(min(v),max(v)) for k,v in brute.items()}
exact = (HERE/'sweep-exact.txt').read_text().splitlines()[2:]
replay = (HERE/'sweep-replay.txt').read_text().splitlines()[1:]
folded = (HERE/'sweep-slack.txt').read_text().splitlines()[2:]
assert len(exact)==len(replay)==len(folded)==12
for a,b,c in zip(exact,replay,folded,strict=True):
    x,y,z = a.split(),b.split(),c.split()
    assert x[:-1]==y[:-1] and x[-1]=='0'
    assert y[:3]==z[:3] and y[4]==z[7]
    assert int(y[-1])>0 and int(y[3])<=int(y[4])

# The earlier expectation of identical endpoint counts failed. Test the
# relation that actually follows from monotone rounding, including the exception.
from sweep_rounding_check import study
differences = (HERE/'sweep-rounding-check.txt').read_text().splitlines()[1:]
changed = []
for i,(row,line) in enumerate(zip(study(),differences,strict=True)):
    assert ' '.join(map(str,row))==line
    src,rounded = replay[i//2].split(),folded[i//2].split()
    assert list(row[:3])==src[:3] and row[3]==('low','high')[i%2]
    assert row[4]==int(src[5+i%2]) and row[5]==int(rounded[10+i%2])
    assert row[6]==row[5]-row[4]>=0
    if row[6]:
        assert 0<row[7]<=row[8]<F(1,10**21)
        changed.append(row[:7])
assert changed==[('raw','scaled','squared_drift','high',0,7,7)]
