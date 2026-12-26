"""Post hoc audit of the code change and the printed reversal pattern."""
from pathlib import Path
from itertools import product
import numpy as np
from measure import get_inputs, S
from independent import inputs


def test():
    ref, states = get_inputs()
    history = [ref, states['main'], states['both']]
    raw = np.stack([inputs(x)[:,0] for x in history])
    for x, row in zip(history,raw):
        np.testing.assert_array_equal(S.packed(x)[0][:,[0,2]], row[:2].T)
    np.testing.assert_array_equal(raw[0,0], [127,253,127,253])
    assert np.argwhere(raw[1:,0] != raw[0,0]).tolist() == [[0,0]]
    assert np.argwhere(raw[1:,2] != raw[0,2]).tolist() == [[0,0]]
    assert raw[1,0,0] == 128 and raw[1,1,0] == 13
    text = Path(__file__).with_name('SwitchResults.md').read_text()
    rows = [line.split('|')[1:-1] for line in text.splitlines()
            if line.startswith('| ') and 'Predicted coverage' not in line]
    assert len(rows) == 16
    names = ('early wet-first','early dry-first','late wet-first','late dry-first')
    labels = {', '.join(n for n,use in zip(names,bits) if use) or 'none'
              for bits in product((True,False), repeat=4)}
    assert {row[0].strip() for row in rows} == labels
    for label, a, b in rows:
        for value in (float(a),float(b)):
            assert abs(value) > .001
            assert (value < 0) == ('early wet-first' in label)
    assert text.count('8 reversals, 0 ties and 8 positive margins.') == 2
    assert text.count('Cells in every reversal — early wet-first.') == 2


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
