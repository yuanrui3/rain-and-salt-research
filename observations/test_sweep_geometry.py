"""Synthetic controls for the reconstruction and separate score arithmetic."""
from math import sqrt,fsum
from pathlib import Path
import numpy as np
from sweep_geometry import recover, direct, length_cos, check, audit

here = Path(__file__).resolve().parent


def reject(call):
    try:
        call()
    except AssertionError:
        return
    raise AssertionError('invalid example admitted')


def fixture(x,e,l):
    # Early readings have midpoint zero and late readings have midpoint x.
    ef,er,lf,lr = e/2,-e/2,x+l/2,x-l/2
    def rms(z):
        return sqrt(fsum(a*a for a in z)/len(z))
    g = recover(*(rms(z) for z in (lf-ef,lr-er,lr-ef,lf-er,x,e)))
    target = np.array([[fsum(a*b for a,b in zip(i,j,strict=True))/len(i)
                        for j in (x,e,l)] for i in (x,e,l)])
    check(g,target)
    bank = np.zeros((5,len(x),4,16,4))
    for j,t in enumerate((0,1,3,4)):
        for i,a,b in [(t,ef,lf),(4-t,er,lr)]:
            bank[i,:,0,:,j] = a[:,None]
            bank[i,:,2,:,j] = b[:,None]
    check(g,direct(bank))
    return length_cos(g)[1]


x = np.array([.1,.03,.25])
y = np.array([-.02,.19,.04])
zero = x*0
assert fixture(zero,zero,zero) is None
assert fixture(x,zero,y) is None
assert fixture(x,y,zero) is None
assert abs(fixture(x,x,x)-1)<1e-12
assert abs(fixture(x,y,-y)+1)<1e-12
assert abs(fixture(x,y,np.array([.16,.08,-.3])))<1
reject(lambda: recover(0,0,0,0,1,0))
reject(lambda: recover(-1,1,1,1,0,1))
reject(lambda: check(np.eye(3),np.zeros((3,3))))
scores = audit((here/'cross-clock.txt').read_text().splitlines())
rows = (here/'sweep-geometry.txt').read_text().splitlines()
assert len(rows)==20
visited = set()
for row in rows[1:9]:
    p,a,e,l,c,d,res,eig = row.split()
    assert (p,a) not in visited
    visited.add((p,a))
    assert abs(float(res))<=1e-15 and float(eig)>=-1e-15
    # Reverse the reported summary and reconstruct the two sweep energies.
    for sign,pair in [(-1,('FF','RR')),(1,('FR','RF'))]:
        actual = fsum(scores[p,a,k][0]**2 for k in pair)/2
        model = scores[p,a,'average'][0]**2+(float(e)**2+float(l)**2+2*sign*float(d))/4
        assert abs(actual-model)<1e-15
    assert abs(float(c)*float(e)*float(l)-float(d))<1e-15
assert len(visited)==8
seen = set()
for row in rows[10:]:
    p,k,label,*v = row.split()
    assert label=='change' and k!='fixed' and (p,k) not in seen
    seen.add((p,k))
    def error(a,t):
        return scores[p,a,t][1]
    arms = ('main','both','scaled','coarse')
    expected = [error(a,k)-error(a,'fixed') for a in arms]
    for a in ('main','scaled','coarse'):
        gap = lambda t: error('both',t)-error(a,t)
        expected.append(gap(k)-gap('fixed'))
    for r,t in zip(v,expected,strict=True):
        assert abs(float(r)*1e-6-t)<5.1e-13
assert len(seen)==10

article = (here/'SweepGeometry.md').read_text()
for row in rows[1:9]:
    p,a,e,l,c,*_ = row.split()
    name = 'Packed' if p=='byte' else 'Raw'
    key = f'| {name} | {a} | {float(e)*1e6:.3f} | {float(l)*1e6:.3f} | {float(c):.6f} |'
    assert article.count(key)==1
assert max(float(row.split()[6]) for row in rows[1:9])<3e-22
for k,cols in [('FF',(0,1,4)),('average',(0,1))]:
    r, = [row.split()[3:] for row in rows if row.startswith(f'byte {k} change ')]
    assert all(f'{abs(float(r[i])):.3f}' in article for i in cols)
