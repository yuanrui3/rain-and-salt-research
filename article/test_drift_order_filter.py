"""Independent block and contrast evaluation."""
from drift_order_filter_oracle import np,blocks,lift,variants,HERE,predictions,metrics,indices,mean_unit,independent,product

ramp = np.arange(16,dtype=float).reshape(16,1)
assert blocks(ramp,2).ravel().tolist()==[2.5,4.5,10.5,12.5]
assert not np.array_equal(blocks(ramp,2),ramp.reshape(4,4,1).mean(axis=1))
for grid,expected in [('linear',1/16),('power',1/32)]:
    assert lift(np.array([[.5,0]]),grid,True)[0,0]==expected
constant = np.tile([0.,0.,1.],(16,1))
for h,g,b,p,y in variants(constant):
    assert np.all(y==[0,0,1])
for point in [[.126,0,1],[0,0,-1],[np.inf,0,1]]:
    try:
        list(variants(np.tile(point,(16,1))))
    except ValueError:
        continue
    raise AssertionError(point)
lines = iter((HERE/'drift-order-filter.txt').read_text().splitlines()[1:])
for k,x,f in predictions():
    before = metrics(x)[0]
    seen = set()
    for h,g,b,p,y in variants(x):
        groups = indices(h)
        target = mean_unit(x,groups)
        ref,a = metrics(target)
        oracle = independent(x,g,b,p,groups)
        np.testing.assert_allclose(y,oracle,rtol=0,atol=1e-15)
        after,d = metrics(oracle)
        fields = next(lines).split()
        assert fields[:8]==list(map(str,[k,h,g,b,p,before,ref,after]))
        assert list(map(int,fields[8:10]))==[np.sum((a>1e-12)&(d<=1e-12)),np.sum((a<=1e-12)&(d>1e-12))]
        err = np.sqrt(((oracle-target)**2).sum(axis=-1)).max()
        np.testing.assert_allclose([err,abs(d-a).max()],list(map(float,fields[10:])),rtol=6e-13,atol=2e-15)
        seen.add((h,g,b,p))
    assert seen=={(h,g,b,p) for h,g in product([2,4],['linear','power'])
                  for b,p in [(0,'ideal'),(12,'codes'),(16,'codes'),(12,'sites'),(16,'sites')]}
assert k==32 and not list(lines)
