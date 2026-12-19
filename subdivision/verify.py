"""Post-run audit of published component RMS values on the same training pairs."""
from pathlib import Path
import numpy as np
import compare as c


def independent_rollout(start, events, method, parts):
    # Expand the weather stream first, without using the study's rollout loop.
    weather = np.repeat(events, parts, axis=1)
    weather[:, :, 2] /= parts
    state = start.copy()
    for j in range(weather.shape[1]):
        state = method(state, weather[:, j])
        if j+1 == 4*parts:
            common = state.copy()
    return common, state


def audit(section, states, targets, label):
    rows = section.split('RMS_order_drift\n')[1].split('method calls')[0].splitlines()
    truth = c.surface.packed(targets)
    mask = c.surface.smooth((truth[:, 0]/255.-.04)/.90)
    reference = c.surface.material(truth[:, 2]/255., mask, 'reference')
    outputs = [c.surface.material(c.surface.packed(z)[:, 2]/255., mask, 'neural') for z in states]
    thickness = [np.maximum(-z[:, 0], 0.) for z in states]
    amount = np.maximum(-targets[:, 0], 0.)
    # Column order is wet direct, dry direct, wet split, dry split.
    transform = np.array([[1, 1, 1, 1], [1, -1, 1, -1],
                          [-1, -1, 1, 1], [-1, 1, 1, -1]]) / 4.
    for channel, samples, truth in (
            ('thickness', np.stack(thickness)[:, :, None, None], amount[:, None, None]),
            ('roughness', np.stack(outputs)[..., 3:], reference[..., 3:]),
            ('normal', np.stack(outputs)[..., :3], reference[..., :3])):
        d = samples-truth
        data = np.stack([d[0, ::2], d[0, 1::2], d[1, ::2], d[1, 1::2]])
        coeff = transform @ data.reshape(4, -1)
        rms = np.sqrt((coeff**2).sum(1)/(512*d.shape[2]))
        row, = [r for r in rows if r.startswith(label+' '+channel+' ')]
        np.testing.assert_allclose(np.r_[rms, 4*rms[3]], np.array(row.split()[2:], float),
                                   rtol=0, atol=5.01e-10)


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    start, events = c.pond.generate('train')
    archive = Path(__file__).with_name('results.txt').read_text().split('washout pairs')
    targets = independent_rollout(start, events, c.solver(10), 1)
    for label, method in [('coarse', c.solver(3600)), ('learned', c.pond.fit(start, events))]:
        direct, split = [independent_rollout(start, events, method, n) for n in (1, 8)]
        for section, one, eight, ref in zip(archive, direct, split, targets, strict=True):
            audit(section, (one, eight), ref, label)
    print('PASS 60 archived component and drift values from expanded paths and matrix projections')


if __name__ == '__main__':
    main()
