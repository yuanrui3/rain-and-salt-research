"""Independent scalar traversal, zero-boundary controls and work accounting."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import numpy as np
import liquid_product as p
from test_frozen_product import codes,iterate

fs = p.fs


def controls():
    def run(state,a,seconds):
        event = np.zeros((1,11))
        event[0,2] = seconds
        rate = tuple(np.array([v],float) for v in (a,2.,.75,.5))
        with patch.object(fs,'rates',return_value=rate),patch.dict(fs.rollout.advance.__globals__,rates=lambda e:rate):
            values,frozen,liquid,linear = p.advance(np.array([state],float),event)
        ref = iterate(*state,seconds,a,2.,.75,.5)
        np.testing.assert_allclose(values[0],ref,atol=1e-14,rtol=0)
        return tuple(values[0]),bool(frozen[0]),bool(liquid[0]),bool(linear[0])
    for h,a,seconds,expected in [
            (1,0,0,(False,False)),(1,0,1800,(False,False)),
            (1,0,1801,(False,True)),(1,1,4140,(False,True)),
            (0,1,3600,(False,False)),(1.5,-1,3600,(False,False)),
            (-1,1,3600,(False,False)),(-1,0,3600,(True,False))]:
        assert run((h,.25),a,seconds)[1:3]==expected
    result,frozen,liquid,linear = run((1.25,0),-1,3600)
    assert linear and not frozen and not liquid and result==(-.125,.1875)
    first,_,liquid,_ = run((1.,0),0,3600)
    assert liquid and first==(.25,0)
    later,_,liquid,_ = run(first,-1,3600)
    assert not liquid and later==(-.75,.328125)


def replay():
    z,e,_ = fs.study.select(*fs.rollout.generate('train'))
    independent = [z.copy(),z.copy()]
    totals = np.zeros((3,4),int)
    tally = np.zeros(4,int)
    def audit(before,event,out,frozen,liquid,linear,t,j):
        previous = independent[t]
        np.testing.assert_allclose(before,previous,atol=1e-10,rtol=0)
        expected = e[:,min(j,3)].copy()
        if j>=3:
            if (j==3) != bool(t):
                expected[:,2] = 480
            else:
                expected[:,2] -= 480
        assert np.array_equal(expected,event)
        costs = []
        for i,(a,b,g,r) in enumerate(zip(*fs.rates(expected),strict=True)):
            seconds = int(event[i,2])
            count = (seconds+1799)//1800
            h,x = previous[i]
            signs = [np.sign(h)]
            for offset in range(0,seconds,1800):
                dt = min(seconds-offset,1800)/3600
                h += a*dt
                if h<=0:
                    x = x+(g-x)*min(1.,r*dt) if h<0 else 0.
                else:
                    h /= 1+b*dt
                    x = 0.
                signs.append(np.sign(h))
            ice = count>1 and max(signs)<0
            wet = count>1 and min(signs)>0
            naive = count>1 and previous[i,0]>0 and previous[i,0]+a*(seconds/3600)>0
            assert (ice,wet,naive)==(frozen[i],liquid[i],linear[i])
            tally[:] += [ice,wet,naive,naive and not wet]
            costs.append((count,1 if ice else count,1 if ice or wet else count))
            previous[i] = h,x
        np.testing.assert_allclose(out,previous,rtol=0,atol=1e-10)
        assert np.array_equal(fs.surface.packed(out)[:,[0,2]],np.array([codes(*row) for row in previous]))
        for side in (0,1):
            for k,steps in enumerate(zip(*costs[side::2],strict=True)):
                slots = sum(32*max(steps[i:i+32]) for i in range(0,164,32))
                bound = sum(32*((sum(n>=l for n in steps)+31)//32) for l in range(1,max(steps)+1))
                totals[k] += [sum(steps),164*max(steps),slots,bound]
    buf = StringIO()
    with redirect_stdout(buf):
        counts,work = p.report(audit)
    assert np.array_equal(work,totals) and np.array_equal(counts,tally)
    return buf.getvalue()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    result = replay()
    text = Path(__file__).with_name('LiquidProduct.md').read_text()
    for line in result.splitlines():
        if not line.startswith('state '):
            assert line in text
    print(result,end='')
