"""Independent scalar predictions, schedule combinations, and finite optima."""
from itertools import product,combinations
from clip_allocation import F,solve,choices,recover,assess
from test_patch_drift import inputs,load_model,response,scalar,np


def controls():
    for slopes in product((-1,0,1),repeat=4):
        t = [(F(i-1),F(i-1+s)) for i,s in enumerate(slopes)]
        mid,lo,hi,eps = solve(t)
        vals = [assess(t,set(pair)) for pair in combinations(range(4),2)]
        assert min(vals)==lo and max(vals)==hi
        assert sum(vals)/len(vals)==mid
    assert solve([(F(0),F(0))]*4)[3]==0
    assert solve([(F(1),F(0)),(F(0),F(1))])[3]==F(1,2)
    assert solve([(F(1),F(1))]*2)[3] is None


def verify():
    controls()
    g,c,records = inputs()
    model = load_model()
    material = scalar(model,'neural',100)
    ref = response(scalar(model,'reference',100),c,g,'float')[...,9:17]
    gate = np.tile(g.reshape(-1,2),(1,2)).ravel()
    arms = {k:response(material,v,gate,'float')[...,9:17] for k,v in records.items()}
    selections = {}
    for gain,terms in recover():
        cap = 1/gain if gain else np.inf
        independent = {}
        for k,y in arms.items():
            diffs = np.minimum(y,cap)-np.tile(np.minimum(ref,cap),(1,2,1,1))
            a,b,d,e = diffs.transpose(1,0,2,3)
            values = [np.mean((x-z)**2,axis=(1,2)) for x,z in ((a,b),(d,e),(a,e),(d,b))]
            independent[k] = np.array([np.mean(values[:2],axis=0),np.mean(values[2:],axis=0)]).T
            known = {0:dict(both=.0003643028080939,main=.0003643074364597,coarse=.000262144733925),
                     64:dict(both=.0001988935469954,main=.0001874720219324,coarse=.000134748463825)}
            assert abs(np.sqrt(np.mean(independent[k]))-known[gain][k])<1e-12
        for (a,b),pairs in terms.items():
            direct = independent[a]-independent[b]
            np.testing.assert_allclose(direct,np.array(pairs,dtype=float),atol=1e-15,rtol=1e-9)
            mid,lo,hi,eps = solve(pairs)
            slopes = np.sort(direct[:,1]-direct[:,0])
            for order,expected in [(slopes,lo),(slopes[::-1],hi)]:
                measured = np.mean(direct[:,0])+sum(order[:82])/164
                assert abs(measured-float(expected))<1e-16
            if not gain and b=='main':
                assert lo<mid<0<hi and F('0.00022572')<eps<F('0.00022573')
            else:
                assert lo>0 and eps is None
        selections[gain] = choices(terms['both','main'])
    assert selections[0]==selections[64]


if __name__=='__main__':
    verify()
