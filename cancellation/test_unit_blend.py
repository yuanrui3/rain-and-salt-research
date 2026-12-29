import numpy as np
from unit_blend import blend, angular, scores, alternate

x, y, z = np.eye(3)
for a, b, expected in [(x, y, (x+y)/np.sqrt(2)), (y, y, y), (x, .6*x+.8*z, (2*x+z)/np.sqrt(5))]:
    for value in (blend(a, b)[1], angular(a, b)):
        np.testing.assert_allclose(value, expected, atol=1e-12, rtol=0)
for fn in (blend, angular):
    try:
        fn(x, -x)
    except ValueError:
        continue
    raise AssertionError('antipodes accepted')
reference = np.broadcast_to(x, (1, 2, 2, 1, 3))
alt = reference.copy()
alt[0, 0, 1, 0] = y
unit = blend(reference, alt)[1]
for method in (scores, alternate):
    np.testing.assert_allclose(method(unit, reference), (2-np.sqrt(2))*np.array([.25, .5, 1.]),
                               atol=1e-12, rtol=0)
print('PASS half angles, equal and opposite inputs, no normalization after subtraction')
