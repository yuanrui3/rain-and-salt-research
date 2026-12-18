"""Rebuild the CPU-only material calibration model using training groups only."""
import numpy as np

from ice import WEIGHTS, _basis, _features, _mlp, _target


def fit():
    rng = np.random.default_rng(7331)
    x = np.vstack([_features(rng.random((256, 2)), np.full(256, state), seed)
                   for seed in range(16) for state in (.1, .25, .4, .6, .8, 1.)])
    y = _target(x)
    net = {}
    for layer, (ni, no) in enumerate(((9, 24), (24, 24), (24, 3)), 1):
        net[f"w{layer}"] = rng.normal(0, np.sqrt(2 / (ni+no)), (ni, no))
        net[f"b{layer}"] = np.zeros(no)

    first = {k: np.zeros_like(v) for k, v in net.items()}
    second = {k: np.zeros_like(v) for k, v in net.items()}
    t = 0
    for _ in range(24):
        for idx in rng.permutation(len(x)).reshape(-1, 256):
            t += 1
            h, g, out = _mlp(x[idx], net)
            e3 = (out - y[idx]) * (2.0/out.size)
            e2 = (e3 @ net["w3"].T) * (1-g*g)
            e1 = (e2 @ net["w2"].T) * (1-h*h)
            grad = dict(w3=g.T@e3, b3=e3.sum(axis=0),
                        w2=h.T@e2, b2=e2.sum(axis=0),
                        w1=x[idx].T@e1, b1=e1.sum(axis=0))
            for k in net:
                first[k] = 0.9*first[k] + 0.1*grad[k]
                second[k] = 0.999*second[k] + 0.001*grad[k]**2
                net[k] -= 0.003 * (first[k]/(1-0.9**t)) / (
                    np.sqrt(second[k]/(1-0.999**t)) + 1.e-8)
    for mode in ("linear", "procedural"):
        b = _basis(x, mode == "procedural")
        net[mode] = np.linalg.solve(b.T@b + .001*np.eye(b.shape[1]), b.T@y)
    return net


if __name__ == "__main__":
    np.savez(WEIGHTS, **fit())
