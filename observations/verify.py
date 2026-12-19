"""Rebuild the three main tables by grouping on duration and reducing paired arrays.

Uses the same fit and physics. This audits schedules, grouping, metrics and
printed results, independently of the scalar physics checks in study.py.
"""
from pathlib import Path
import numpy as np
from study import pond, surface, solver


def gap(a):
    return np.subtract(*a.reshape(-1, 2, *a.shape[1:]).swapaxes(0, 1))


def root_mean_square(x):
    return np.linalg.norm(x.ravel()) / np.sqrt(x.size)


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    lines = [line.split() for line in Path(__file__).with_name('results.txt').read_text().splitlines()]
    checked = set()

    def compare(keys, *metrics):
        matches = [r for r in lines if r[:len(keys)] == list(map(str, keys))
                   and len(r) == len(keys) + len(metrics)
                   and r[len(keys)] not in ('early', 'late')]
        assert len(matches) == 1 and keys not in checked
        np.testing.assert_allclose(np.array(matches[0][len(keys):], float), metrics,
                                   atol=1.01e-9, rtol=0)
        checked.add(keys)

    init, history = pond.generate('train')
    fitted = pond.fit(init, history)
    start = init
    for j in range(3):
        start = pond.advance(start, history[:, j], 10)
    event = history[:, 3]
    mins = event[:, 2] / 60
    aligned = np.arange(8, 145, 8)
    assert aligned[np.isin(aligned / 8, aligned)].tolist() == [64, 128]
    keep = (mins >= 24) & (mins < 60)
    assert keep.sum() == 328
    ref = pond.advance(start, event, 10)
    fine = pond.advance(start, event, 2)
    target = gap(pond.thickness(ref))
    sensitivity = gap(pond.thickness(fine))
    gate = surface.smooth((surface.packed(ref[keep])[:, 0]/255. - .04)/.90)
    np.testing.assert_array_equal(np.bincount((gate > 0).reshape(-1, 2).sum(1)), [63, 17, 84])

    def channels(a, mode='neural'):
        return gap(surface.material(surface.packed(a)[:, 2]/255., gate, mode))

    truth = channels(ref[keep], 'reference')
    selected = keep[::2]
    for name, update in [('limit', solver(0)), ('coarse', solver(3600)), ('learned', fitted)]:
        def run(d, lengths):
            rows = mins == d
            state = start[rows]
            e = event[rows].copy()
            assert sum(lengths) == d
            for length in lengths:
                e[:, 2] = length * 60
                state = update(state, e)
            return state

        for policy in ('read', 'commit'):
            outputs = []
            for time in ('early', 'late'):
                q = np.empty_like(start[keep])
                for d in range(24, 57, 8):
                    steps = [8, d - 8]
                    if time == 'late':
                        steps.reverse()
                    q[mins[keep] == d] = run(d, [d] if policy == 'read' else steps)
                x = pond.thickness(q)
                m = channels(q)
                err = m - truth
                compare((name, policy, time), abs(x-pond.thickness(ref[keep])).mean(),
                        abs(gap(x)-target[selected]).mean(), abs(gap(x)-sensitivity[selected]).mean(),
                        abs(err[..., 3]).mean(), np.sqrt((err[..., :3]**2).sum(-1)).mean())
                outputs.append((x, m, surface.packed(q)[:, 2]))
            (a, m, f), (b, n, g) = outputs
            diff = m-n
            compare((name, policy), root_mean_square(a-b), root_mean_square(gap(a-b)),
                    root_mean_square(diff[..., 3]),
                    np.linalg.norm(diff[..., :3].ravel())/np.sqrt(diff[..., 3].size),
                    (f != g).sum(), ((f != g) & (gate == 0)).sum())

        parts = []
        for d in (64, 128, 'pooled'):
            if d == 'pooled':
                data = np.concatenate(parts, axis=1)
            else:
                rows = mins[::2] == d
                data = np.stack([gap(pond.thickness(run(d, [d]))),
                                 gap(pond.thickness(run(d, [d//8]*8))),
                                 target[rows], sensitivity[rows]])
                parts.append(data)
            a, b, t, u = data
            compare((d, len(a), name), root_mean_square(a-b),
                    *(abs(x-y).mean() for y in (t, u) for x in (a, b)))

    for seconds in (0, .001, 1, 60):
        e = event.copy()
        e[:, 2] = seconds
        coarse = pond.advance(start, e, 3600)
        learned = fitted(start, e)
        for name, diff in [('limit', pond.advance(start, e, 0)-start),
                           ('coarse', coarse-start), ('learned', learned-start),
                           ('learned_vs_coarse', learned-coarse)]:
            h, r = abs(diff).T
            compare((seconds, name), h.mean(), h.max(), r.mean(), r.max())
    assert len(checked) == 43
    print('PASS 43 rows including paired thickness, material responses and short calls')


if __name__ == '__main__':
    main()
