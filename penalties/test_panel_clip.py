"""Deterministic clipping with fixed exposure and post-readout noise."""
from patch_panel import np,points,MODES,load_model,derivative,response,score,RINGS,EPS
from panel_reference import ordinary,reference


def audit(x):
    y = response(x)[:,1:].reshape(-1,4,8)
    original = ordinary(x)[:,1:].reshape(y.shape)
    jac = derivative(x)[:,1:].reshape(y.shape+(3,))
    hand = reference(x,True)[:,1:].reshape(jac.shape)
    prior = score(jac)
    assert np.all(prior[:,0:1]>prior[:,1:]+EPS)
    for g in (1/16,1/4,1,4,16,64):
        ambiguous = np.abs(g*y-1)<=EPS
        ok = ~ambiguous.any(axis=(1,2))
        active = g*y<1
        assert np.array_equal(active[ok],(original*g<1)[ok])
        result = score(np.where(active[...,None],g*jac,0.))
        assert np.all(result[ok]/g<=prior[ok]+1e-7)
        prior[ok] = result[ok]/g
        oracle = []
        for matrix,raw in zip(hand[ok],original[ok]):
            expected = []
            for rows,values in zip(matrix,raw):
                keep = rows[values<1/g]
                expected.append(0. if len(keep)<3 else g*np.linalg.svd(keep,compute_uv=False)[2]/np.sqrt(8))
            oracle.append(expected)
        z = result[ok]
        np.testing.assert_allclose(z,np.array(oracle).reshape(-1,4),rtol=1e-7,atol=1e-7)
        best = z.max(axis=1)
        winners = z>=best[:,None]-EPS
        tied = winners.sum(axis=1)>1
        single = winners & ~tied[:,None]
        assert single.sum()+sum(tied)==sum(ok)
        print('gain',g,'boundary',int(ambiguous.sum()),'excluded',int((~ok).sum()),
              'ties',int(tied.sum()),'all-low',int(sum(best<=EPS)),
              'different-set',int(sum(~single[:,0])),'excludes-5',int(sum(~winners[:,0])))
        for i,angle in enumerate(RINGS):
            counts = active[ok,i].sum(axis=1)
            print(angle,int(sum(8-counts)),int(sum(counts<3)),int(sum(z[:,i]<=EPS)),
                  '%.8e'%np.median(z[:,i]) if len(z) else 'NA',int(single[:,i].sum()))


if __name__=='__main__':
    model = load_model()
    for mode in MODES:
        print(mode)
        audit(points(model,mode))
