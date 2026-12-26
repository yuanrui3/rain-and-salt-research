"""Cross-check registered fields before computing peaks on changed symbol pairs."""
import numpy as np

TOL = 1e-12


def validate(pairs,canonical,evaluate):
    keys = sorted(set(pairs))
    if not keys:
        raise ValueError('Missing fields')
    outputs = []
    for name in ('First','Second'):
        normals,roughness = evaluate(keys,name)
        assert normals.shape==(len(keys),16,3) and roughness.shape==(len(keys),16)
        assert np.isfinite(normals).all() and np.isfinite(roughness).all()
        np.testing.assert_allclose(np.linalg.norm(normals,axis=2),1,atol=TOL,rtol=0)
        groups = {}
        for k,pair in enumerate(keys):
            groups.setdefault(canonical(*pair),[]).append(k)
        fields = {}
        for label,indices in groups.items():
            for values in (normals,roughness):
                assert np.max(np.ptp(values[indices],axis=0))<=TOL
            fields[label] = normals[indices[0]],roughness[indices[0]]
        outputs.append((normals,roughness,fields))
    for i in (0,1):
        np.testing.assert_allclose(outputs[0][i],outputs[1][i],atol=TOL,rtol=0)
    return [o[2] for o in outputs]


def peaks(field_sets,comparisons):
    if len(field_sets)!=2:
        raise ValueError('Expected two material paths')
    pairs = sorted(set(comparisons))
    result = []
    for fields in field_sets:
        chord = rough = 0.
        for left,right in pairs:
            a,r = fields[left]
            b,s = fields[right]
            chord = max(chord,float(np.max(np.linalg.norm(a-b,axis=1))))
            rough = max(rough,float(np.max(abs(r-s))))
        result.append((chord,rough))
    np.testing.assert_allclose(*result,atol=TOL,rtol=0)
    return result[0]
