"""Exact mixed responses on an independently reconstructed floating grid."""
from fractions import Fraction
from test_patch_drift import inputs,response,scalar,load_model,np,Path


def check():
    lines = Path(__file__).with_name('patch-cone.txt').read_text().splitlines()
    triple,lights,units,matrix,high,low = [x.split() for x in lines]
    assert triple[:4]==['triple','0','7','30'] and abs(float(triple[-1]))<1e-12
    assert lights[0]=='lights' and units[0]=='units'
    ids = list(map(int,lights[1:]))
    weights = list(map(int,units[1:]))
    assert len(set(ids))==len(ids)==len(weights)==8 and 0<=min(ids)<=max(ids)<33
    assert min(weights)>0 and sum(weights)==10**8
    basis = scalar(load_model(),'neural',100)
    gate,_,codes = inputs()
    values = []
    for row,name in [(high,'both'),(low,'main')]:
        assert row[0]==name
        y = response(basis,codes[name],np.tile(gate.reshape(164,2),2).ravel(),'float')
        # Every binary64 sample is dyadic. Choose a common denominator for
        # these inputs before any light addition, subtraction or squaring.
        z = np.ascontiguousarray(y[...,ids]).reshape(-1,len(ids))
        parts = [float(v).as_integer_ratio() for v in z.flat]
        scale = max(b for a,b in parts)
        numer = [a*(scale//b) for a,b in parts]
        it = iter(numer)
        totals = [sum(next(it)*w for w in weights) for _ in range(len(z))]
        assert next(it,None) is None
        a,b,c,d = np.array(totals,dtype=object).reshape(164,4,16).transpose(1,0,2)
        drift = (c-d)-(a-b)
        s = Fraction(sum(u*u for u in drift.flat),drift.size*(scale*10**8)**2)
        assert abs(s-Fraction(row[1]))<Fraction(1,10**18)
        values.append(s)
    diff = values[0]-values[1]
    band = Fraction(1,10**12)
    assert matrix[0]=='matrix' and diff< -band
    assert abs(diff-Fraction(matrix[1]))<Fraction(1,10**18)
    assert abs(-diff-band-Fraction(matrix[2]))<Fraction(1,10**18)


if __name__=='__main__':
    check()
