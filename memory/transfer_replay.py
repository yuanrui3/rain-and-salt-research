"""Independent path replay with SVD forecasts and action-by-action rendering."""
from transfer_score import audit,ROOT
from transfer_report import RULES
import numpy as np


def verify(result,prior,read=audit.read):
    paths,rows = result[:2]
    occupied = [set() for _ in range(4)]
    for j,filename in enumerate(('finer.jsonl','pairs.jsonl')):
        w,arrival,y,_ = read(ROOT/filename)
        def tick(x):
            a,b = float(x).as_integer_ratio()
            return (131072*a+b)//(2*b)
        z = np.array(list(map(tick,arrival)))
        predictions = {n:np.full_like(y,np.nan) for n in RULES}
        groups = []
        for f in range(4):
            test = np.arange(1024).reshape(32,4,8)[:,f,:].ravel()
            train = np.setdiff1d(np.arange(1024),test)
            groups.append(test)
            upper = np.array(prior[2][f,'upper'])
            np.testing.assert_array_equal(paths[f,'upper'],upper)
            np.testing.assert_array_equal(paths[f,'middle'],prior[2][f,'middle'])
            known = np.digitize(z[train],upper)
            occupied[f].update(z[train])
            if j==1:
                assert set(upper)<=occupied[f]
            byrank = {}
            for n in RULES:
                ranks = np.digitize(z,paths[f,n])
                np.testing.assert_array_equal(ranks[train],known)
                key = ranks[test].tobytes()
                if key not in byrank:
                    x = np.column_stack((w,ranks,np.zeros(1024)))
                    byrank[key] = audit.solve(x,y,train,test)
                predictions[n][test] = byrank[key]
        ref = audit.render(y,'reference')
        cached = {}
        for n,p in predictions.items():
            assert np.isfinite(p).all()
            key = p.tobytes()
            if key not in cached:
                residual = audit.render(p,'neural')-ref
                delta = residual[:,1]-residual[:,0]
                errors = np.column_stack((abs((p-y)[:,1]-(p-y)[:,0]),
                    np.abs(delta[:,:,3]).mean(1),np.sqrt((delta[:,:,:3]**2).sum(2)).mean(1)))
                cached[key] = [errors[t].mean(0) for t in groups]
            for f,val in enumerate(cached[key]):
                expected = list(map(float,rows[f,n][3*j:3*j+3]))
                np.testing.assert_allclose(val,expected,atol=1e-9,rtol=0)
