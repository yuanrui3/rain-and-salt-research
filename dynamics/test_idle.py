"""Text-only cross-check of paired contrast claims. No fits or archive reads."""
import re
from fractions import Fraction as Q
from pathlib import Path
from hashlib import sha256
root=Path(__file__).resolve().parents[1]
path=root/'dynamics/results.txt'
assert __debug__ and sha256(path.read_bytes()).hexdigest()=='f2da970faee6f6f4f4957932213129e78c46544532c78a57d4d54c082d4bfdc6'
assert sha256((root/'fit.py').read_bytes()).hexdigest()=='e3fe08428065c27439fa5877c5a35b474d251962ad7355119bf18b555dd5e1e9'
results={}
for block in re.split(r'\n\n(?=(?:test|longer) vs )',path.read_text())[1:]:
    top,_,*rows=block.splitlines()
    group,_,ref=top.split()[:3]
    pairs,quiet,strong,neg=map(int,re.findall(r'\d+',top))
    assert pairs==128 and strong>0 and neg==0
    def method(name):
        parts,=[line.split()[1:] for line in rows if line.startswith(name+' ')]
        return list(map(Q,parts))
    s,c=method('stream'),method('coarse')
    assert c[0]<s[0] and c[1]<s[1] and s[-1]==0 and c[-2]==0
    delta,lo,hi=map(Q,re.findall(r'[+-]\d+\.\d+',next(x for x in rows if x.startswith('Idle MAE stream minus coarse'))))
    assert abs(s[2]-c[2]-delta)<=Q(15,10**6)
    assert lo<delta<hi
    results[group,ref]=(int(s[-2]),quiet,strong,delta>0,lo<=0<=hi)
assert results=={('test','fine'):(5,16,95,False,True),('test','finer'):(4,18,95,False,False),
                 ('longer','fine'):(1,16,99,True,True),('longer','finer'):(1,16,96,False,True)}
print('four paired summary checks passed')
