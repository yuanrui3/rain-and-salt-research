from itertools import permutations
from statistics import pvariance, mean
import numpy as np
from sweep_spread import moments, bound

for n in (4,8):
    assignments = set(permutations(list(range(4))*(n//4)))
    a = np.arange(n*4).reshape(n,4)
    for x in (a,a%7,a*a%9,np.zeros_like(a),np.eye(n,4)):
        values = [sum(float(r[j]) for r,j in zip(x,z,strict=True))/n for z in assignments]
        m,v = moments(x)
        assert abs(m-mean(values))<1e-13 and abs(v-pvariance(values))<1e-13
        if m>0:
            assert sum(z<=0 for z in values)/len(values)<=bound(m,v,min(values)>0)+1e-14
assert moments(np.arange(32).reshape(8,4))[1]==0
assert bound(1,1,False)==.5 and bound(1,1,True)==0

from pathlib import Path
from math import ceil
root = Path(__file__).resolve().parent
if __name__=='__main__':
    article = (root/'SweepSpread.md').read_text()
    table = (root/'sweep-spread.txt').read_text().splitlines()[1:]
    assert len(table)==12
    seen = set()
    for line in table:
        p,a,metric,*values = line.split()
        seen.add((p,a,metric))
        m,s,q,b = map(float,values)
        assert abs(q-s*s/(m*m+s*s))<1e-12
        if p=='byte' and metric=='squared_drift':
            assert b==q
            assert article.count(f'| both minus {a} | {m*1e9:.3f} | {s*1e9:.3f} | {ceil(b*10000)/100:.2f}% |')==1
        else:
            assert b==0.
    assert len(seen)==12
