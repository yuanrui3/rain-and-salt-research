"""Reconstruct each timing combination with independent materials and lights."""
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction
from test_patch_drift import inputs,load_model,response,scalar,np,Path
from clip_pair import run


def verify(old,article):
    with redirect_stdout(StringIO()) as log:
        run()
    records = iter(log.getvalue().splitlines())
    g,c,arms = inputs()
    model = load_model()
    u = scalar(model,'neural',100)
    ref = response(scalar(model,'reference',100),c,g,'float')[...,9:17]
    gate = np.tile(g.reshape(-1,2),(1,2)).ravel()
    matched = {(r[1],r[2]):float(r[4]) for r in map(str.split,old.splitlines()) if r[0]=='15'}
    for gain,tag in [('0','linear'),('64','64')]:
        cap = np.inf if gain=='0' else 1/64
        truth = np.minimum(ref,cap)
        totals = {}
        for name,codes in arms.items():
            y = np.minimum(response(u,codes,gate,'float')[...,9:17],cap)
            wet,dry = y[:,::2],y[:,1::2]
            target = truth[:,0]-truth[:,1]
            ms = []
            for i in range(2):
                for j in range(2):
                    e = (wet[:,i]-dry[:,j])-target
                    assert e.size==20992
                    ms.append(np.dot(e.ravel(),e.ravel())/e.size)
            a,b,d,f = ms
            scores = np.sqrt([(a+f)/2,sum(ms)/4,(b+d)/2])
            line = next(records).split()
            assert line[:2]==[gain,name] and line[6]=='RMS'
            np.testing.assert_allclose(ms,list(map(float,line[2:6])),atol=1e-16,rtol=1e-9)
            np.testing.assert_allclose(scores,list(map(float,line[7:])),atol=1e-12,rtol=1e-9)
            assert abs(scores[0]-matched[tag,name])<1e-12
            label = {'both':'Higher','main':'Lower','coarse':'Coarse solver'}[name]
            prefix = 'Linear' if gain=='0' else 'Gain 64'
            assert '| '+' | '.join([prefix,label,*('%.3f'%(1e6*v) for v in scores)])+' |' in article
            totals[name] = scores
        for first,second in [('both','main'),('both','coarse'),('main','coarse')]:
            r = next(records).split()
            assert r[:4]==[gain,first,second,'root']
            diff = totals[first]-totals[second]
            assert list(map(int,r[6:]))==[int(v>1e-10)-int(v< -1e-10) for v in diff]
            if gain=='0' and second=='main':
                q = Fraction(r[4])
                assert Fraction('0.50068883')<q<Fraction('0.50068884')
                gap = totals[first]**2-totals[second]**2
                assert abs(float(q)-gap[0]/(gap[0]-gap[2]))<1e-8
            else:
                assert r[4]=='none' and np.all(diff>1e-10)
    assert not list(records)


if __name__=='__main__':
    root = Path(__file__).parent
    verify((root/'clip-transfer.txt').read_text(),(root/'ClipPair.md').read_text())
