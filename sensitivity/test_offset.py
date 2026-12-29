"""Offset aligned with a shape direction, orthogonal to it, or redundant."""
import numpy as np
from offset import MODES, information

e = np.eye(6)
a = e[:, :2]
noise = np.ones(6)
# After removing brightness the constant direction has four entries of one.
# Whitening an independent offset divides its information by 1 + 4.
u = np.array([0, 0, 1, 1, 1, 1])/2
v = np.array([0, 0, 1, -1, 0, 0])/np.sqrt(2)
w = np.array([0, 0, 0, 0, 1, -1])/np.sqrt(2)
q = np.array([0, 0, 1, 1, -1, -1])/2
for mode, coefficient in zip(MODES, [1., .2, 0.], strict=True):
    for direction, expected in [(u, coefficient), (q, 1.)]:
        b = np.column_stack((direction, v, w))
        matrix, rank, score = information(a, b, noise, 1., mode)
        np.testing.assert_allclose(matrix, np.diag([expected,1,1])/2, atol=1e-12, rtol=0)
        assert rank == 2+int(expected > 0) and abs(score-np.sqrt(expected/2)) < 1e-12
        redundant = np.column_stack((np.ones(6), e[:,0]))
        if direction is q:
            check = information(redundant, b, noise, 1., mode)[0]
            np.testing.assert_allclose(check, np.eye(3)/2, atol=1e-12, rtol=0)
print('PASS aligned, orthogonal and redundant offset controls')

# Residualizing before whitening gives the wrong decision on unequal noise.
# A common brightness coefficient must fit readings 1 and 2. Reading 2 is noisy.
a = np.column_stack((np.array([1,1,0,0,0,0]), e[:,2]))
b = np.column_stack((3*e[:,0], 5*e[:,3], 5*e[:,4]))
noise = np.array([1., 8., 1., 1., 1., 1.])
value = information(a, b, noise, 1., 'shared')[2]
assert abs(value-3/np.sqrt(130)) < 1e-12
wrong = b-a @ np.linalg.lstsq(a, b, rcond=None)[0]
wrong = np.linalg.svd(wrong/(np.sqrt(2)*noise[:,None]), compute_uv=False)[-1]
assert value < 1 < wrong
print('PASS unequal-noise order control')
