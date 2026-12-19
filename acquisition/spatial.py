"""Signed drift error under a spatial permutation. Protocol in Spatial.md."""

from itertools import product
import numpy as np

import study
import verify

N = 12
BOXES = ((1, 1), (2, 2), (3, 3), (2, 3), (3, 2))
POINTS = list(product(range(N), repeat=2))
EPS = 1e-10


def operator(h, w):
    matrix = np.zeros((N*N, N*N))
    for i, (r, c) in enumerate(POINTS):
        for y, x in product(range(h), range(w)):
            matrix[i, ((r+y) % N)*N+(c+x) % N] += 1/(h*w)
    study.same(matrix.sum(axis=1), 1)
    return matrix


def invisible(k, length):
    return k != 0 and (length*k) % N == 0


def ranks(operators):
    for group in [(1,), (2,), (1, 2), (1, 2, 3), (1, 2, 4), (1, 2, 3, 4)]:
        boxes = [BOXES[i] for i in group]
        zero = [(r, c) for r, c in POINTS
                if all(invisible(r, h) or invisible(c, w) for h, w in boxes)]
        stacked = np.vstack([operators[b] for b in boxes])
        observed = N*N-np.linalg.matrix_rank(stacked, tol=EPS)
        study.same(observed, len(zero))
        print('nullity', '+'.join('%dx%d' % b for b in boxes), len(zero))


def coords(tile):
    if tile:
        xy = np.array([[1, 3, 5], [3, 1, 5]])
        return np.array([(xy[r % 2, c % 3]/8, .125) for r, c in POINTS])
    return (np.array(POINTS)[:, ::-1]+.5)/N


def swap(array):
    copy = array.copy()
    copy[1] = array[1, :, np.arange(N) ^ 1].swapaxes(0, 1)
    return copy


def fault(array):
    def drift(field):
        response = field[:, 0]-field[:, 1]
        return response[1]-response[0]
    altered = swap(array)
    study.same(swap(altered), array)
    study.same(drift(array.copy())-drift(array), 0)
    residual = drift(altered)-drift(array)
    # Pairwise signs without indexing the permuted path.
    difference = array[1, 0]-array[1, 1]
    top = difference[1::2]-difference[::2]
    study.same(residual[::2], top)
    study.same(residual[1::2], -top)
    return residual


def fields(mode, tile):
    points = coords(tile)
    model = study.load_model()
    frost = .85*study.observations()[:2, 0]
    field = []
    for i, schedule in enumerate(('one', 'four')):
        for j, ab in enumerate((True, False)):
            f = frost[i, j]
            study.same(f, verify.frost(ab, schedule, 120))
            surface = study.evaluate(points, f, 0, 1, model, mode)
            study.same(surface, [verify.material(pt, f, mode) for pt in points])
            field.append(surface)
    return np.array(field).reshape(2, 2, N, N, 4)


def measure(field, operators):
    shifted = swap(field)
    for i, j in product(range(2), repeat=2):
        def records(z):
            return sorted(map(tuple, z[i, j].reshape(-1, 4)))
        study.same(records(field), records(shifted))
    material = fault(field)
    print('roughness %.12f normal %.12f' %
          (study.rms(material[..., 3]), study.rms(np.linalg.norm(material[..., :3], axis=-1))))
    radiance = study.shade(field)
    study.same(study.shade(shifted), swap(radiance))
    residual = fault(radiance)
    for (h, w), matrix in operators.items():
        pooled = (matrix @ residual.reshape(N*N, 4)).reshape(N, N, 4)
        # Independently pool all four inputs before taking signed differences.
        direct = sum(np.roll(radiance, (-r, -c), axis=(2, 3))
                     for r, c in product(range(h), range(w)))/(h*w)
        moved = sum(np.roll(swap(radiance), (-r, -c), axis=(2, 3))
                    for r, c in product(range(h), range(w)))/(h*w)
        weights = np.array([[-1, 1], [1, -1]])
        study.same(pooled, np.einsum('ij,ijxyk->xyk', weights, moved-direct))
        per_lamp = np.sqrt(np.mean(pooled*pooled, axis=(0, 1)))
        print('%dx%d image %.12f lights %d' %
              (h, w, study.rms(pooled), np.count_nonzero(per_lamp > EPS)))


if __name__ == '__main__':
    operators = {b: operator(*b) for b in BOXES}
    ranks(operators)
    for mode, tile in product(('reference', 'neural'), (True, False)):
        print(mode, 'tile' if tile else 'grid')
        measure(fields(mode, tile), operators)
