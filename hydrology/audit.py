"""Independent checks for H1. Supply the original report or reproduce in memory."""
import contextlib
from hashlib import sha256
from io import StringIO
from math import fsum, isclose, tanh
from pathlib import Path
import sys
import numpy as np

import hydro as h


def integral(theta,t):
    a,b,c,d = theta
    z = t/24
    # Antiderivatives of the three Bernstein polynomials and the extra cubic.
    return 24*(a*(1-(1-z)**3)/3+b*z*z*(1-2*z/3)+c*z**3/3-d*z*z*(1-z)**2/2)


def hourly(theta):
    a,b,c,d = theta
    state = []
    x,g,q = 12.,65.,0.
    for i in range(24):
        z = (2*i+1)/48
        u = a+z*(2*(b-a)-d+z*(a-2*b+c+3*d-2*d*z))
        x,g,q = x+u-x/48,g+x/48-g/840,q+g/840
        state.append((x,g,q))
    return np.array(state)


def scalar_fit(theta):
    # One set of 9 coefficients per output, assembled in state-major order.
    design,values = [],[]
    a,b,c,d = theta
    for i in range(32):
        z = (2*i+1)/64
        u = (1-z)*((1-z)*a+z*b)+z*((1-z)*b+z*c)+d*z*(1-z)*(2*z-1)
        bank = [tanh(3*z-3*j/7) for j in range(8)]
        v = [z]+[z*y for y in bank]
        dv = [1/24]+[(y+3*z*(1-y*y))/24 for y in bank]
        gain = [y/48 for y in v]
        loss = [y/840 for y in v]
        soil = [y+r for y,r in zip(dv,gain)]
        ground = [y+r for y,r in zip(dv,loss)]
        design.extend([soil+[0]*18,[-y for y in gain]+ground+[0]*9,
                       [0]*9+[-y for y in loss]+dv])
        values.extend([u-12/48,12/48-65/840,65/840])
    q,r = np.linalg.qr(np.array(design),mode='reduced')
    coefficients = np.linalg.solve(r,q.T@values).reshape(3,9)
    result = []
    for t in range(1,25):
        z = t/24
        row = [z]+[z*tanh(3*z-3*j/7) for j in range(8)]
        result.append([12,65,0]+coefficients@row)
    return np.array(result)


def recover():
    basis = [scalar_fit(case) for case in h.TRAIN]
    head = h.fit(h.TRAIN,True)
    for theta in h.TEST:
        a,b,c,d = theta
        coeff = (1-a-b-c,a,b,c)
        op = sum(r*w for r,w in zip(basis,coeff))
        own = scalar_fit(theta)
        ref = h.series(theta)
        reconstructed = h.series((a,b,c,0))
        actual = h.predict(head,theta,True)
        assert np.max(abs(op-actual))<1e-7
        assert np.max(abs(scalar_fit((a,b,c,0))-actual))<1e-7
        assert np.max(abs(own-h.predict(h.fit([theta],False),theta,False)))<1e-7
        water = [77+integral(theta,t) for t in range(1,25)]
        assert np.max(abs(ref.sum(axis=1)-water))<1e-9
        yield ref,water,{'persistence':np.tile([12.,65.,0.],(24,1)),
                         'Euler':hourly(theta),'PINN':own,'operator':op,
                         'sensor-exact':reconstructed}


def summary(rows,method):
    errors = [[],[],[]]
    balance = []
    invalid = 0
    for ref,water,models in rows:
        for t,estimate in enumerate(models[method]):
            x,g,q = estimate
            invalid += int(not (0<=x<=59.4 and g>=0 and q>=0))
            balance.append(abs(fsum(estimate)-water[t]))
            for i in range(3):
                errors[i].append(abs(estimate[i]-ref[t,i]))
    return [fsum(col)/len(col) for col in errors]+[max(balance),invalid]


def agree(numbers,reported):
    assert len(numbers)==len(reported)
    assert all(isclose(x,float(y),abs_tol=5e-9,rel_tol=5e-8)
               for x,y in zip(numbers,reported)),(numbers,reported)


def audit(text):
    lines = iter(text.splitlines())
    rows = list(recover())
    assert len(rows)==8
    delta = abs(rows[6][0][-1]-rows[7][0][-1])/2
    assert round(float(delta[0]),9)==.312913446
    agree(delta,next(lines).split()[-3:])
    for group,block in [('ordinary',rows[:6]),('aliased',rows[6:])]:
        assert next(lines).split()[0]==group
        for label in ('persistence','Euler','PINN','operator','sensor-exact'):
            line = next(lines).split()
            assert line[0]==label and len(line)==6
            values = summary(block,label)
            agree(values[:4],line[1:5])
            assert values[4]==int(line[5])
            if label=='Euler':
                base = values
            if label=='operator' and group=='ordinary':
                passed = all(x<y for x,y in zip(values[:3],base[:3]))
                passed = passed and values[3]<=.01 and values[4]==0
                assert next(lines)=='ordinary screen '+str(passed)
            if group=='aliased' and label in ('operator','sensor-exact'):
                assert values[3]>=1.5-1e-9
                for i in range(3):
                    worst = max(abs(models[label][-1,i]-ref[-1,i]) for ref,_,models in block)
                    assert worst>=delta[i]-1e-9
    assert next(lines)=='PASS reference, derivative, initial state and sensor controls'
    assert not list(lines)
    for ref,water,models in rows[-2:]:
        nominal = models['sensor-exact']
        assert abs(sum(nominal[-1])-water[-1])<1e-9
        assert abs(abs(sum(nominal[11])-water[11])-1.5)<1e-9
    print('PASS scalar updates, QR fits, affine equivalence, scores and midpoint control')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    for file,digest in [('hydro.py','33b6c7ce7a201836b2244c96eb94a84b6cf3847050662506ab8e4aa8e4db97c3'),
                        ('AuditPlan.md','a4986491b462651b2b155e5fd604c9f9279b673405524c9b3c9e83514a8a057f')]:
        assert sha256(Path(__file__).with_name(file).read_bytes()).hexdigest()==digest
    if len(sys.argv)==2:
        audit(Path(sys.argv[1]).read_text())
    else:
        assert len(sys.argv)==1
        output = StringIO()
        with contextlib.redirect_stdout(output):
            h.evaluate()
        audit(output.getvalue())
