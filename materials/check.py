"""Run the locked synthetic calibration and registration checks."""
import hashlib
from pathlib import Path

import numpy as np

from ice import evaluate, load_model

MODES = ("base", "linear", "procedural", "frozen", "neural")
STATES = (.15, .45, .7, .95)
SEEDS = range(100, 104)


def compare(uv, seed, model):
    def series(mode):
        return np.stack([evaluate(uv, s, seed, 1, model, mode) for s in STATES])

    ref = series("reference")
    results = []
    for mode in MODES:
        rows = series(mode)
        n, truth = rows[:, :, :3], ref[:, :, :3]
        angle = 2 * np.arcsin(np.clip(np.linalg.norm(n-truth, axis=2)/2, 0, 1))
        d = rows[:, :, 3] - ref[:, :, 3]
        results.append([np.degrees(angle).mean(), np.abs(d).mean(),
                        np.abs(d[-1] - d[0]).mean()])
    return np.array(results)


def bounds_and_masks(uv, seed, model):
    mask = np.linalg.norm(uv - 0.5, axis=1) < .38
    assert mask.any() and (~mask).any()
    f = uv[:, 0]
    flat = evaluate(uv, 0, seed, 1, model, "base")
    full = evaluate(uv, f, seed, 1, model)
    cut = evaluate(uv, f, seed, mask, model)
    melt = evaluate(uv, 0, seed, mask, model)
    ramp = evaluate(uv, f, seed, uv[:, 1], model)
    assert np.array_equal(melt, flat)
    assert np.array_equal(cut[~mask], flat[~mask])
    assert np.array_equal(cut[mask], full[mask])
    assert np.max(np.abs(full[~mask] - flat[~mask])) > 0
    all_rows = np.vstack([flat, full, cut, melt, ramp])
    assert np.isfinite(all_rows).all()
    err = np.max(np.abs(np.linalg.norm(all_rows[:, :3], axis=1) - 1))
    assert err < 1e-12
    assert np.all((all_rows[:, 3] >= .04) & (all_rows[:, 3] <= 1))
    assert np.all(all_rows[:, 2] > 0)
    return err


def project(uv, camera):
    p = np.column_stack([uv, np.ones(len(uv))]) @ camera.T
    return p[:, :2] / p[:, 2:]


def resample(screen, camera, seed, model):
    # Project surface points into B, then query four neighboring pixel centers.
    xy = screen * 256 - .5
    cell = np.floor(xy)
    neighbors = np.asarray([[0, 0], [1, 0], [0, 1], [1, 1]])
    centers = (cell[:, None, :] + neighbors + .5) / 256
    uv = project(centers.reshape(-1, 2), np.linalg.inv(camera))
    assert np.all((uv >= 0) & (uv <= 1))
    field = evaluate(uv, .7, seed, 1, model).reshape(-1, 4, 4)
    weight = np.prod(1-np.abs((xy-cell)[:, None, :] - neighbors), axis=2)
    return np.sum(field * weight[:, :, None], axis=1)


def registration(uv, seed, model):
    a = np.array([[.94, -.02, .04], [.04, .93, .01], [.03, -.02, 1]])
    b = np.array([[.72, -.22, .23], [.09, .84, .08], [.21, -.06, 1]])
    pa, pb = project(uv, a), project(uv, b)
    interior = np.column_stack([uv, pa, pb])
    common = np.all((interior > .04) & (interior < .96), axis=1)
    assert np.sum(common) > len(uv)/2
    ua = project(pa[common], np.linalg.inv(a))
    ub = project(pb[common], np.linalg.inv(b))
    a0 = evaluate(ua, .7, seed, 1, model)
    b0 = evaluate(ub, .7, seed, 1, model)
    returned = evaluate(project(project(ub, a), np.linalg.inv(a)), .7, seed, 1, model)
    err = np.max(np.abs(a0-b0))
    back = np.max(np.abs(a0-returned))
    assert err < 1e-10 and back < 1e-12
    sampled = resample(pb[common], b, seed, model)
    slipped = resample(pb[common], b, seed + 100, model)
    sample_mae = np.abs(a0 - sampled).mean()
    slip_mae = np.abs(a0 - slipped).mean()
    assert slip_mae > sample_mae
    return common.sum(), err, back, sample_mae, slip_mae


def check():
    if not __debug__:
        raise RuntimeError("Run without -O so that invariant checks are enabled.")
    model = load_model()
    rng = np.random.default_rng(1947)
    for name in ("Design.md", "ice.py", "train.py", "check.py", "calibration.npz"):
        print(name, hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest())
    print("Four synthetic ice instances, 4096 UVs each, 4 frost states each.")
    print("seed  method      normal_deg_MAE roughness_MAE delta_roughness_MAE")
    scores, checks = [], []
    for seed in SEEDS:
        uv = rng.random((4096, 2))
        scores.append(compare(uv, seed, model))
        checks.append((seed, bounds_and_masks(uv, seed, model), *registration(uv, seed, model)))
    for seed, table in zip([*SEEDS, "all"], [*scores, np.mean(scores, axis=0)]):
        for mode, row in zip(MODES, table):
            print(f"{str(seed):5s} {mode:11s} {row[0]:14.7f} {row[1]:13.7f} {row[2]:19.7f}")
    print("Zero mask leaks or melt remnants. No changes in retained mask area.")
    print("seed  max_norm_err  common  max_reproj  max_return  bilinear_MAE  changed_ID_MAE")
    for seed, norm, common, proj, back, sample, fault in checks:
        print(f"{seed}   {norm:.3e}    {common}    {proj:.3e}   {back:.3e}   {sample:.7f}     {fault:.7f}")


if __name__ == "__main__":
    check()
