"""Score both complete normal maps. The plan and the codec are fixed."""
from itertools import product
import numpy as np
import normal_pair as model

TIMES = (2, 3, 7, 8, 10, 12, 13, 14, 16)
MATERIALS = ('analytic', 'table', 'neural')
GRIDS = ('out', 'in')
HEADER = 'time material spatial grid mode bytes status down E D C length2 direction2'


def row(source, mode, spatial, incoming):
    args = mode, spatial, incoming
    try:
        raw = model.encode(source, *args)
    except ValueError:
        return '0 encode - - - - - -'
    if len(raw) != 476:
        raise AssertionError('wrong number of bytes')
    try:
        decoded = model.decode(raw, *args)
    except ValueError:
        return '476 decode - - - - - -'
    e, d, c, down = model.metrics(source, decoded)
    size, direction = model.response_terms(source, decoded)
    if not np.isclose(size + direction, d*d, rtol=1e-12, atol=1e-26):
        raise ArithmeticError('chord decomposition')
    status = 'down' if down else 'ok'
    values = (e, d, c, size, direction)
    if not np.isfinite(values).all():
        raise ArithmeticError('nonfinite score')
    return '476 {} {} '.format(status, down)+' '.join(format(x, '.17g') for x in values)


def rows(records):
    yield HEADER
    seen = set()
    for time, material, source in records:
        if (time, material) in seen:
            raise ValueError('repeated input')
        seen.add((time, material))
        for spatial, grid, mode in product(model.CODECS, GRIDS, model.MODES):
            key = f'{time} {material} {spatial} {grid} {mode}'
            yield key+' '+row(source, mode, spatial, grid == 'in')
    if seen != set(product(TIMES, MATERIALS)):
        raise ValueError('incomplete replay')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from trace import inputs
    for line in rows(inputs()):
        print(line)
