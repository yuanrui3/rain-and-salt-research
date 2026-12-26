"""Independent full-state comparison against the reported endpoint matrix."""
from pathlib import Path
import hashlib
import numpy as np
from check import MODES, compare, load_model


def audit():
    root = Path(__file__).parent
    for line in (root/'results.txt').read_text().splitlines()[:5]:
        name, digest = line.split()
        assert hashlib.sha256((root/name).read_bytes()).hexdigest() == digest
    rows = [line.split('|')[1:-1] for line in
            (root/'CrossResults.md').read_text().splitlines()
            if line.startswith(('| 10', '| Mean'))]
    assert [r[0].strip() for r in rows] == ['100','101','102','103','Mean']
    printed = np.array([r[1:] for r in rows], float)
    model = load_model()
    matrix = np.zeros((5,5))
    points = np.random.default_rng(1947).random((4,4096,2))
    for j, draw in enumerate(points):
        for i in range(4):
            results = compare(draw, 100+i, model)
            matrix[i,j] = results[MODES.index('procedural'),2] - results[MODES.index('linear'),2]
    matrix[4,:4] = matrix[:4,:4].sum(axis=0)/4
    matrix[:,4] = matrix[:,:4].sum(axis=1)/4
    np.testing.assert_allclose(matrix, printed, atol=5.01e-13, rtol=0)
    print('PASS five hashes, sixteen cells, eight marginal means and grand mean')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit()
