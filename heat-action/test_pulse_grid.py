"""Integer displacement enumeration at all phase knots for the 88-cell save."""
from fractions import Fraction as F
from pathlib import Path
from pulse_offset import summary
from pulse_unknown import risk
HERE = Path(__file__).resolve().parent
import numpy as np

k = 88
# In units of 1/(2K) clock spacings all midpoint phases, and all
# half-integer crossings of their nearest clock boundary, are integral.
centers = np.arange(1,2*k,2,dtype=np.int64)
offsets = np.arange(2*k,dtype=np.int64)[:,None]
def summed(b):
    residues = (centers*b-offsets+k)%(2*k)-k
    # On each open interval between rows the slopes all equal -1.
    # The minimizer is either an endpoint or the mean residue inside.
    sums = (residues**2).sum(axis=1)
    slopes = residues.sum(axis=1)
    # A tie at -k must start at +k to move to the right in phase.
    slopes += (residues==-k).sum(axis=1)*2*k
    t = np.clip(slopes,0,k)
    minima = sums*k-2*slopes*t+t*t
    integral = int((3*sums-3*slopes+k).sum())
    d = 4*k*k*b*b
    base = F(351,4*k)
    return tuple(base+F(351,d)*v for v in
                 (int(sums[0]),F(int(minima.min()),k),F(integral,6*k),int(sums.max())))

table = {b:summed(b) for b in range(k,1650)}
assert all(v==summary(k,b) for b,v in table.items())
report = (HERE/'pulse-offset.txt').read_text().splitlines()
for i,row in enumerate(report[1:5]):
    passed = min(b for b,v in table.items() if v[i]<=1)
    last = max(b for b,v in table.items() if v[i]>1)
    assert list(map(int,row.split()[1:]))==[passed,last,last+1]

# The hidden optimum uses the phase-1/2 nearest switch throughout.
# Its averaged displacement adds exactly one twelfth of a spacing squared.
def hidden(b):
    residues=(centers*b)%(2*k)-k
    return F(351,4*k)+F(351*k,12*b*b)+F(351*int((residues**2).sum()),4*k*k*b*b)

data = (HERE/'pulse-unknown.txt').read_text().splitlines()
for b in range(2*k,1905):
    assert risk(k,b)==hidden(b)
for row in data[4:]:
    b,u,w,h,c=row.split()
    b=int(b)
    assert tuple(map(F,(u,w,h)))==(*summed(b)[2:],hidden(b))
    assert F(h)<=F(c)
article = (HERE/'PulseUnknown.md').read_text()
display = [r.strip(' |').replace(',','').split(' | ') for r in article.splitlines()
           if r.startswith('| ') and r[2].isdigit()]
assert len(display)==5 and all(v in [r.split()[:4] for r in data[4:]] for v in display)
print('PASS 1562 phase grids, 1729 hidden-offset clocks and selected fractions')
