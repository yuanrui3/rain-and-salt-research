"""Rebuild the return timeline and check the two separate controls."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'normal-geometry'))
from restart_material_score import replay, support, material, surface


def timeline(step):
    runs = replay(step)[:2]
    state = np.stack([x[0] for x in runs])
    codes = np.stack([x[1] for x in runs])
    h, r = state.transpose(2, 0, 1)
    assert h.shape == (2, 721) and h[0, 0] > h[1, 0] > 0
    cov = codes[..., 0]
    mask = np.vectorize(support, otypes=[float])(cov)
    continuous = .85*r*surface.smooth(np.maximum(-h, 0.)/1.6)
    byte = codes[..., 2]/255.
    events = [h, h < 0, cov, mask > 0]
    starts = [int(np.flatnonzero(a != b)[0]) for a, b in events]
    assert cov[0, 360] != cov[1, 360]
    for f in (continuous, byte):
        n, rough = material(f, mask, 'Second')
        joint = np.ones(721, dtype=bool)
        for field in (n, rough):
            delta = (field[0]-field[1]).reshape(721, -1)
            rms = np.linalg.norm(delta, axis=1)/4
            assert np.all(np.abs(rms-1e-10) > 1e-12)
            assert rms[360] == 0 and rms[420] > 1e-10
            joint &= rms > 1e-10
        starts.append(int(np.flatnonzero(joint)[0]))
    return starts


def clock(t):
    minutes, seconds = divmod(t*10, 60)
    return f'{minutes}:{seconds:02d}'


def verify():
    text = (ROOT/'article/ReturnVisit.md').read_text()
    a, b = timeline(0), timeline(10)
    labels = ['Stored heat', 'Presence of ice', 'Coverage byte',
              'Positive mask versus zero mask', 'Both material channels with continuous frost',
              'Both material channels with byte frost']
    for name, x, y in zip(labels, a, b, strict=True):
        assert f'| {name} | {clock(x)} | {clock(y)} |' in text
    assert f'**{a[-1]-a[2]} sampling intervals**' in text
    assert f'**{b[-1]-b[2]}** under ten-second stepping' in text
    assert (a[3]-a[2])*10 == 710 and (a[5]-a[4])*10 == 240
    assert '11 minutes 50 seconds' in text and 'another four minutes' in text

    summary = (ROOT/'contact/PilotResults.md').read_text()
    for event, tick in [('First sustained clearance', 1507), ('Trace eviction', 2700),
                        ('Last observation', 3999)]:
        assert f'| {event} | {tick},' in summary and f'tick {tick}' in text
    assert '3999, post-update | Both differences remained 209.903 µm' in summary
    assert '209.903 µm' in text and 'No image was rendered.' in text

    lines = (ROOT/'acquisition/SweepMissing.md').read_text().splitlines()
    for method in ('reference', 'neural'):
        for precision in ('continuous', 'byte'):
            pos = lines.index(f'{method} {precision} 1.0')
            name, win, tie, loss, before, after, improved = lines[pos+1].split()
            assert name == 'covered' and int(tie) == 0
            assert int(win)+int(loss) == 12*4*4
            if precision == 'continuous':
                assert int(win) == int(loss) == 96 and int(improved) == 12
                assert float(after) < float(before)
                assert f'helped in {win} individual losses and hurt in {loss}' in text
            else:
                assert int(loss) == 192 and int(improved) == 0
                assert float(after) > float(before)
                assert f'With byte frost it hurt in all {loss}' in text
    assert 'No experiment here observes contact, changing surface height and visible recovery together.' in text


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    print('PASS return timeline, two visits, reported contact chronology and sweep contrasts')
