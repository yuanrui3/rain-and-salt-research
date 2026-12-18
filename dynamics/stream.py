"""Frozen frost pilot. Run with Python 3 and NumPy. All paths are relative to this file."""
import hashlib
import io
import json
import runpy
import sys
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent
TAU = np.array([150., 600., 2400.])  # seconds
FILES = {
    "pairs.jsonl": "81cb5187de1ff1658de0683ca31a7da73449e5be6dcaff18e4cc572facc698fa",
    "finer.jsonl": "99e791def45623a65c2c0c508e43b6aa6eefaa20ced4450b8cf440780885b9de",
    "fit.py": "e3fe08428065c27439fa5877c5a35b474d251962ad7355119bf18b555dd5e1e9",
}


def load():
    """Use exactly the previous baseline fits, with both permutations assigned to one split."""
    for name, digest in FILES.items():
        if hashlib.sha256((INPUT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Frozen input changed: {name}")
    old = sys.argv
    try:
        sys.argv = ["fit.py", str(INPUT / "pairs.jsonl")]
        with redirect_stdout(io.StringIO()):
            ref = runpy.run_path(str(INPUT / "fit.py"))
    finally:
        sys.argv = old
    rows = ref["records"]
    fine_rows = [json.loads(line) for line in (INPUT / "finer.jsonl").read_text().splitlines()]
    assert len(rows) == len(fine_rows)
    assert all(a[:4] == b[:4] and a[4][1] == b[4][1] for a, b in zip(rows, fine_rows))
    assert np.array_equal(ref["splits"], np.repeat(["train", "test", "longer"], [1024, 256, 256]))
    data = dict(group=ref["groups"], split=ref["splits"], wet_first=ref["order"].astype(bool),
                fine=ref["y"], finer=np.array([r[4][0] for r in fine_rows]), coarse=ref["coarse"],
                ordered=ref["preds"]["order-aware MLP"], unordered=ref["preds"]["unordered MLP"])
    return data, np.array([r[2] for r in rows]), np.array([r[3] for r in rows])


def advance(z, weather, seconds, heat):
    """Exact ODE step for fixed leaky integrators under one constant forcing segment."""
    t, rh, wind, cloud, rain = weather.T
    rate = np.column_stack((np.ones_like(t), t, rh, wind, cloud, rain,
                            rain > 0, np.maximum(-t, 0), np.full_like(t, heat)))
    alpha = -np.expm1(-seconds[:, None] / TAU)
    return z + alpha[:, :, None] * (rate[:, None, :] - z)


def trajectory(initial, blocks, pieces=1):
    """Branch after arrival. Preserve event boundaries and the 180 s heater pulse."""
    def step(z, block, heat=False):
        for _ in range(pieces):
            z = advance(z, block[:, 1:], block[:, 0] / pieces, heat)
        return z

    arrival = np.zeros((len(initial), len(TAU), 9))
    for block in blocks.transpose(1, 0, 2):
        arrival = step(arrival, block)
    action = blocks[:, -1].copy()
    action[:, 0] = 180.
    states = np.stack([arrival, step(arrival, action), step(arrival, action, True)], axis=1)
    return np.concatenate((np.broadcast_to(initial[:, None, None], states.shape[:2] + (1,)),
                           states.reshape(len(initial), 3, -1)), axis=2)


def readout(states, targets):
    """Fit a shared scalar readout on training surfaces at all three time points."""
    x, y = states.reshape(-1, states.shape[-1]), targets.reshape(-1, 1)
    center, scale = x.mean(0), np.maximum(x.std(0), 1e-8)
    x = (x - center) / scale
    rng = np.random.default_rng(205)
    w = [rng.normal(0, .2, (x.shape[1], 32)), np.zeros(32), rng.normal(0, .15, (32, 1)), np.zeros(1)]
    m, v = [np.zeros_like(p) for p in w], [np.zeros_like(p) for p in w]
    for epoch in range(1, 401):
        h = np.tanh(x @ w[0] + w[1])
        p = 1 / (1 + np.exp(-(h @ w[2] + w[3])))
        d = (p - y) / len(y)
        back = (d @ w[2].T) * (1 - h*h)
        for i, g in enumerate((x.T @ back, back.sum(0), h.T @ d, d.sum(0))):
            m[i] = .9 * m[i] + .1 * g
            v[i] = .999 * v[i] + .001 * g*g
            w[i] -= .009 * m[i] / (1 - .9**epoch) / (np.sqrt(v[i] / (1 - .999**epoch)) + 1e-8)

    def predict(z):
        h = np.tanh((z - center) / scale @ w[0] + w[1])
        return (1 / (1 + np.exp(-(h @ w[2] + w[3]))))[..., 0]

    return predict


def gap(a):
    return a[::2] - a[1::2]  # wet first minus cold first


def report(data, split, reference):
    ix = data["split"] == split
    truth = data[reference][ix]
    g = gap(truth)[:, -1]
    quiet, strong = np.abs(g) <= .02, np.abs(g) > .2
    print(f"\n{split} vs {reference} | {len(g)} pairs | idle gap counts: "
          f"quiet {quiet.sum()}, strong {strong.sum()}, strongly negative {(g < -.2).sum()}")
    print("               MAE per state        MAE of signed order gaps  idle-park  quietFP signErr")
    methods = ["coarse", "ordered", "unordered", "stream"] + (["fine"] if reference == "finer" else [])
    for name in methods:
        e = data[name][ix] - truth
        pred_gap = gap(data[name][ix])[:, -1]
        false_gap = (np.abs(pred_gap[quiet]) > .2).sum()
        sign_error = (np.sign(g[strong]) != np.sign(pred_gap[strong])).sum()
        numbers = np.r_[abs(e).mean(0), abs(gap(e)).mean(0), abs(e[:, 2] - e[:, 1]).mean()]
        print(f"{name:<10}", " ".join(f"{v:8.5f}" for v in numbers), f"{false_gap:6d} {sign_error:6d}")
    draws = np.random.default_rng(19).integers(0, len(g), (5000, len(g)))
    for base in ("coarse", "ordered"):
        d = (abs(data["stream"][ix, 2] - truth[:, 2]) -
             abs(data[base][ix, 2] - truth[:, 2])).reshape(-1, 2).mean(1)
        lo, hi = np.quantile(d[draws].mean(1), [.025, .975])
        print(f"Idle MAE stream minus {base}: {d.mean():+.5f} [{lo:+.5f}, {hi:+.5f}]")


def main():
    data, initial, blocks = load()
    train = data["split"] == "train"
    z = trajectory(initial, blocks)
    predict = readout(z[train], data["fine"][train])
    data["stream"] = predict(z)
    assert np.all((0 <= data["stream"]) & (data["stream"] <= 1))
    assert z.shape == (1536, 3, 28) and data["stream"].shape == (1536, 3)
    # Heater acts only in the idle branch and nowhere in the preceding states.
    heater = np.arange(9, z.shape[-1], 9)
    assert np.all(z[:, :2, heater] == 0)
    np.testing.assert_allclose(z[:, 2, heater], np.tile(-np.expm1(-180. / TAU), (len(z), 1)))
    rest = np.delete(z, heater, axis=2)
    np.testing.assert_array_equal(rest[:, 1], rest[:, 2])
    print(f"NumPy {np.__version__}, 512 training pairs, 128 per evaluation split")
    print("State columns and order gap columns both follow arrival / parked / idle.")
    print("quietFP counts absolute predicted gaps > .2 when true gap <= .02 in magnitude.")
    print("signErr counts mismatched signs including zero for absolute true gaps > .2.")
    print("Idle MAE differences have 95% paired bootstrap intervals, 5000 draws.")
    for n in (2, 4, 8):
        zs = trajectory(initial, blocks, n)
        err_z = np.abs(zs - z).max()
        err_y = np.abs(predict(zs) - data["stream"]).max()
        print(f"{n} pieces/block: max absolute memory difference {err_z:.3g}, intensity {err_y:.3g}")
        assert max(err_z, err_y) < 1e-10
    for split in ("test", "longer"):
        for reference in ("fine", "finer"):
            report(data, split, reference)
    np.savez_compressed(HERE / "predictions.npz", **data)


if __name__ == "__main__":
    main()
