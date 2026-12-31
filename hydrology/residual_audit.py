"""Signed residual envelopes for fixed H1 fits. Floating point diagnostic only."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import hydro as model


def trapezoids(values, h):
    return h*(values[:-1]+values[1:])/2


def audit(theta, op, weights, quadratic, cells):
    # Fold the branch into coefficients on the nine time features.
    if op:
        branch = np.r_[1., model.rain(theta, model.SENSORS)]
        head = np.einsum('j,ijk->ik', branch, weights.reshape(9,4,3))
    else:
        head = weights
    target = model.reconstruct(theta) if quadratic else theta
    a,b,c,d = target
    z = np.linspace(0., 1., 24*cells+1)
    value, derivative = model.trunk(z)
    state = model.START + value@head
    residual = derivative@head-state@model.M.T
    residual[:,0] -= model.rain(target, z)
    pred = state[cells::cells]
    assert np.max(abs(pred-model.predict(weights, theta, op))) <= 1e-8
    reference, _ = model.reference(target)
    assert np.max(abs(reference-model.series(target))) <= 1e-9
    error = pred-reference
    w = np.abs(head[1:]).sum(axis=0)
    curvature = (108*w/24**3 + np.abs(model.M)@(24*w/24**2)
                 + np.array([2*abs(a-2*b+c)+6*abs(d),0,0])/24**2)
    h = 1./cells
    hours = model.HOURS
    pad = curvature.sum()*hours*h*h/12
    totals = []
    for sign in (1, -1):
        rates = np.maximum(sign*residual, 0.).sum(axis=1)
        integral = np.cumsum(trapezoids(rates, h))[cells-1::cells]
        totals.append(integral)
        observed = np.maximum(sign*error, 0.).sum(axis=1)
        assert np.all(observed <= integral+pad+1e-8)
    signed = np.cumsum(trapezoids(residual.sum(axis=1), h))[cells-1::cells]
    assert np.max(abs(signed-(totals[0]-totals[1]))) <= 1e-10
    out = np.array([np.max(abs(error)), max(t[-1] for t in totals)+pad[-1], pad[-1]])
    assert np.isfinite(out).all()
    return out


def main():
    assert sha256(Path(model.__file__).read_bytes()).hexdigest() == (
        '33b6c7ce7a201836b2244c96eb94a84b6cf3847050662506ab8e4aa8e4db97c3')
    assert sha256(Path(__file__).with_name('Plan.md').read_bytes()).hexdigest() == (
        '7bc94f1ba9286042b1c4430a2592793ef8e6fb4444788ee5770fc370b039d816')
    # t(h-t) has zero endpoint values and |second derivative| = 2.
    h = .25
    raw = trapezoids(np.array([0., 0.]), h)[0]
    area = h**3/6
    assert raw < area and raw+2*h**3/12 == area
    shared = model.fit(model.TRAIN, True)
    rows = {}
    for i,theta in enumerate(model.TEST):
        for op in (False, True):
            weights = shared if op else model.fit([theta], False)
            for quadratic in ((False, True) if op and i>=6 else (False,)):
                group = 'ordinary' if i<6 else ('reconstructed' if quadratic else 'aliased')
                name = 'operator' if op else 'PINN'
                pair = []
                for cells in (32,128):
                    result = audit(theta, op, weights, quadratic, cells)
                    rows.setdefault((name,group,cells), []).append(result)
                    pair.append(result)
                assert abs(pair[0][2]-16*pair[1][2]) <= 1e-10
    print('method group cells_per_hour max_abs_component max_final_bound max_final_pad_mm')
    for key,values in rows.items():
        print(*key, *(f'{v:.10g}' for v in np.max(values,axis=0)))
    print('PASS signed hourly residual checks, numerical diagnostic only')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
