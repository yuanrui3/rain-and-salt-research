"""Independent elementary rotations and sign checks on every published comparison."""
from itertools import product
from pathlib import Path
from math import sin,cos,radians,pi
import numpy as np
from motion_paths import NAMES,poses


def turn_z(a):
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])


def turn_x(a):
    return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])


def elementary(name,i):
    a = radians(10-abs(i-40)/4)
    if name=='twist':
        return turn_z(a)
    if name=='x':
        return turn_x(a)
    if name=='diagonal':
        return turn_z(pi/4) @ turn_x(a) @ turn_z(-pi/4)
    t = 2*pi*i/80
    b = radians(5*(1-cos(t)))
    y = np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])
    x = turn_x(radians(5*sin(t)))
    if name=='loop':
        return y @ x
    return turn_z(radians(15*sin(t))) @ y @ x


def counts(values):
    # Rounded differences must not straddle the declared tolerance.
    assert all(abs(abs(d)-1e-12)>1.1e-14 for d in values)
    less = sum(d < -1e-12 for d in values)
    more = sum(d > 1e-12 for d in values)
    return [less,len(values)-less-more,more]


def main():
    rows = [line.split() for line in Path(__file__).with_name('motion-transfer-checked.txt').read_text().splitlines()]
    assert len(rows)==86
    for path in NAMES:
        matrices = list(poses(path))
        assert len(matrices)==81
        for i,m in enumerate(matrices):
            np.testing.assert_allclose(m,elementary(path,i),atol=1e-14,rtol=0)
        lookup = [r for r in rows if r[0]==path]
        diff,policy = [],[]
        failed = [0,0]
        for arm,kind in product(('both','main'),('byte','continuous')):
            scores = []
            for hold in ('0','1'):
                a,b = [r for r in lookup if r[1:4]==[arm,kind,hold]]
                assert a[:6]==b[:6] and a[6]=='horizontal' and b[6]=='transport'
                for j,r in enumerate((a,b)):
                    assert 0<=float(r[7])<=float(r[8])
                    assert (int(r[11])>0)==(float(r[9])>.01 or float(r[10])>.1)
                    failed[j] += int(r[11])
                    if hold=='0':
                        assert int(r[5])==0 and float(r[12])==0
                diff.append(float(b[7])-float(a[7]))
                scores.append(float(b[7]))
            policy.append(scores[1]-scores[0])
        row, = [r for r in rows if r[:2]==['summary',path]]
        assert list(map(int,row[3:6]+row[7:10]+row[11:]))==counts(diff)+counts(policy)+failed
    print('PASS 405 rotations, matched keys and all motion decisions')


if __name__=='__main__':
    main()
