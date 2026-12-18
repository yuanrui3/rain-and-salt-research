"""Training storms only. Estimate wind exposure from noisy pre-skip readings."""
import argparse
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'shelter'))
import check as base

LABEL = ('original', 'calm', 'quarter wind', 'missing first')
NOISE = (0, 1, 3)
SITES = (8*np.arange(16) + 5)/128
GRIDS = (base.GRID, (np.arange(128)+.5)/128, (np.arange(4096)+.5)/4096)


def step(z, block, site):
    weather = np.broadcast_to(block[:, None], (*site.shape, 10))
    e = np.concatenate((weather[..., :1], site[..., None], weather[..., 1:]), -1)
    return base.advance(z.reshape(-1, 2), e.reshape(-1, 11), 0).reshape(z.shape)


def prefix(start, blocks, site):
    z = np.broadcast_to(start, (*site.shape, 2))
    readings = []
    for b in blocks:
        z = step(z, b, site)
        readings.append(base.packed(z))
    return z, np.stack(readings, 2)


def invert(query, bank, cuda):
    # Byte dot products and squared sums are exact at this length in float64.
    x, y = [v.reshape(*v.shape[:2], -1).astype(float) for v in (query, bank)]
    cost = (x*x).sum(2)[:, :, None] + (y*y).sum(2)[:, None] - 2*x @ y.swapaxes(1, 2)
    mask = cost == cost.min(2, keepdims=True)
    cpu = (mask.cumsum(2) >= (mask.sum(2, keepdims=True)+1)//2).argmax(2)
    if not cuda:
        return cpu
    import torch
    # Independent direct differences, unlike the expanded dot product above.
    a, b = [torch.as_tensor(v, device='cuda', dtype=torch.int32) for v in (x, y)]
    dist = (a[:, :, None] - b[:, None]).square().sum(3, dtype=torch.int32)
    ties = dist == dist.amin(2, keepdim=True)
    rank = ties.cumsum(2, dtype=torch.int32)
    selected = (2*rank >= rank[:, :, -1:]).int().argmax(2).cpu().numpy()
    np.testing.assert_array_equal(cpu, selected)
    return selected


def simulate(case, cuda=False, tiny=False):
    noise, mode = NOISE[case//4], case % 4
    start, pre, post = base.weather()
    n = 4 if tiny else base.N
    start, pre = start[:n, :1], pre[:, :n].copy()
    pre[:, :, 6] *= (1., 0., .25, 1.)[mode]
    def sites(v):
        return np.broadcast_to(v, (n, len(v)))
    truth = sites(SITES)
    _, raw = prefix(start, pre, truth)
    delta = np.random.default_rng(7400+noise).integers(-noise, noise+1, raw.shape)
    obs = np.clip(raw.astype(int)+delta, 0, 255)
    fits = {'known':truth, 'fixed':np.full_like(truth, .5)}
    for grid in GRIDS:
        assert not np.isin(grid, SITES).any()
        _, bank = prefix(start, pre, sites(grid))
        for name, first in [('last', -1), ('history', int(mode == 3))]:
            idx = invert(obs[:, :, first:], bank[:, :, first:], cuda)
            if mode == 1:
                assert (idx == (len(grid)-1)//2).all()
            fits[f'{name} {len(grid)}'] = grid[idx]

    # The post-skip data, including oracle coverage, are used only after inference.
    a, b, c = (v[:n] for v in post)
    def future(site):
        z, _ = prefix(start, pre, site)
        return np.stack([step(step(step(z,u,site),v,site),c,site)
                         for u,v in ((a,b),(b,a))], 2)
    target = future(truth)
    goal = base.mm(target)
    byte = base.packed(target).astype(float)/255
    gate = base.smooth((byte[..., 0]-.04)/.90)
    surface = base.material(byte[..., 2], gate, 'reference')
    scores, storms = {}, {}
    for name, site in fits.items():
        z = future(site)
        x = base.mm(z)
        frost = base.packed(z)[..., 2].astype(float)/255
        pred = base.material(frost, gate, 'neural')
        chord = np.linalg.norm(pred[..., :3]-surface[..., :3], axis=-1)
        angle = np.degrees(2*np.arcsin(np.clip(chord/2, 0, 1)))
        storms[name] = abs(x-goal).mean((1, 2))
        scores[name] = np.array([abs(site-truth).mean(), storms[name].mean(),
                                 abs((x[..., 0]-x[..., 1])-(goal[..., 0]-goal[..., 1])).mean(),
                                 abs(pred[..., 3]-surface[..., 3]).mean(), angle.mean()])
        assert np.isfinite(scores[name]).all()
    assert (scores['known'][:3] == 0).all()
    last, hist = 'last 4096', 'history 4096'
    diff = storms[hist]-storms[last]
    draws = np.random.default_rng(7411).integers(0, n, (5000, n))
    lo, hi = np.quantile(diff[draws].mean(1), [.025, .975])
    if mode == 1:
        assert (diff == 0.).all() and np.array_equal(scores[last], scores[hist])
    passed = (-diff.mean() >= .005 and -diff.mean() >= .10*storms[last].mean()
              and hi < 0 and scores[hist][3] < scores[last][3])
    return scores, (diff.mean(), lo, hi), passed


def report(case, result):
    scores, (d, lo, hi), passed = result
    name, noise = LABEL[case%4], NOISE[case//4]
    lines = [f'# Case {case:02d} · {name} · ±{noise} levels', '',
             '96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. '
             'The order column compares signed differences between the two forecasts. '
             'The surface uses true coverage and predicted frost.', '',
             '| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |',
             '|---|---:|---:|---:|---:|---:|']
    for key, values in scores.items():
        lines.append('| '+key+' | '+' | '.join(f'{x:.8f}' for x in values)+' |')
    lines += ['', f'Dense history minus last thickness error is {d:+.8f} mm. '
              f'The 95% paired interval is [{lo:+.8f}, {hi:+.8f}] mm.', '']
    if case == 0:
        lines += ['The clean primary comparison '+('meets' if passed else 'misses')+
                  ' the [development criteria](README.md).', '']
    lines += [f'Reproduce with `python exposure/study.py --case {case}`. '
              '[All conditions](REPORT.md)']
    return '\n'.join(lines)+'\n'


def row(case, result):
    d, lo, hi = result[1]
    return (f'| [{case:02d}](case-{case:02d}.md) | {LABEL[case%4]} | {NOISE[case//4]} | '
            f'{d:+.8f} | [{lo:+.8f}, {hi:+.8f}] |\n')


def controls(cuda):
    bank = np.array([[[0, 1], [1, 0], [1, 2], [2, 1]]])
    query = np.array([[[1, 1], [0, 0], [2, 1]]])
    np.testing.assert_array_equal(invert(query, bank, cuda), [[1, 0, 3]])
    for case in (1, 5, 9):
        simulate(case, cuda, tiny=True)
    print('PASS lower median and calm ambiguity at all noise levels')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--case', type=int, choices=range(12))
    group.add_argument('--check', action='store_true')
    parser.add_argument('--cuda', action='store_true')
    args = parser.parse_args()
    if sys.flags.optimize:
        raise SystemExit('Assertions required')
    if args.check:
        controls(args.cuda)
    else:
        print(report(args.case, simulate(args.case, args.cuda)), end='')
