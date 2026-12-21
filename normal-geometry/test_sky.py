"""Rebuild the shared-sky and site-dependent counterexample from unit vectors."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product


def dot(u,v):
    return sum(x*y for x,y in zip(u,v))


def main():
    z = (0,0,1)
    x = [(s*F(3,5),0,F(4,5)) for s in (1,-1)]
    y = [(0,s*F(3,5),F(4,5)) for s in (1,-1)]
    u = [(s*F(5,13),0,F(12,13)) for s in (1,-1)]
    blank = [z]*4
    sites = [(u+[z,z],blank),(blank,x+[z,z]),(blank,y+[z,z]),
             (blank,[x[0],z,z,x[1]])]
    matrix = [[F(0)]*3 for _ in range(3)]
    variable = F(0)
    for k,site in enumerate(sites):
        lamp = (0,1,1) if k==1 else (1,0,1)
        assert dot(lamp,lamp)==2 and dot(lamp,z)==1
        for sign,normals in zip((-1,1),site):
            for v in normals:
                assert dot(v,v)==1 and v[2]>0 and 2*v[2]**2>1
            d = [a-b-c+e for a,b,c,e in zip(*normals)]
            for i,j in product(range(3),repeat=2):
                matrix[i][j] += sign*d[i]*d[j]
            a,b,c,e = (max(0,dot(lamp,v)) for v in normals)
            variable += sign*F((a-b-c+e)**2,dot(lamp,lamp))
    coeff = [F(36,25)-F(100,169),F(36,25),F(4,25)]
    assert min(coeff)>0
    assert matrix==[[coeff[i] if i==j else 0 for j in range(3)] for i in range(3)]
    assert variable==F(2,25)-F(50,169)==F(-912,4225)
    assert str(-variable) in Path(__file__).with_name('Sky.md').read_text()
    print('PASS exact common lighting matrix and equal-intensity reversal')


if __name__=='__main__':
    main()
