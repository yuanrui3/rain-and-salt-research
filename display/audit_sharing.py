"""Independent angle-based reconstruction of pure choices and mixture bounds."""
from pathlib import Path
import numpy as np
from audit_balanced import study, forecast, trial, field

HERE = Path(__file__).parent
TOL = 1e-10


def slack(e):
    positive = np.maximum(e,0)
    negative = np.maximum(-e,0)
    vote = np.sign(np.sum(e,axis=-1,keepdims=True))
    return (1-vote)*positive+(1+vote)*negative


def audit(a,b,fields):
    d = abs(a)-abs(b)
    gap = d.mean()
    assert abs(gap-float(fields[4]))<1e-12
    lows = d-slack(a)
    highs = d+slack(b)
    choices = []
    for j, axes in enumerate(((0,1),(1,),(),(0,1),(1,))):
        lower,upper = (d,d) if j<3 else (lows,highs)
        lo = lower.mean(axis=axes).min(axis=-1).mean()
        hi = upper.mean(axis=axes).max(axis=-1).mean()
        left,right,label = fields[5+3*j:8+3*j]
        np.testing.assert_allclose([lo,hi],[float(left),float(right)],atol=1e-12,rtol=0)
        assert lo<=gap+TOL and hi>=gap-TOL
        if j<3:
            # Score the chosen lights from the two error arrays separately.
            z = d.mean(axis=axes,keepdims=True)
            for idx,expected in ((z.argmin(axis=2),lo),(z.argmax(axis=2),hi)):
                def select(x):
                    return np.mean(abs(np.take_along_axis(x,idx[...,None],axis=2)))
                assert abs(select(a)-select(b)-expected)<1e-12
            choices.append((lo,hi))
        opt = choices[j%3]
        forward = 1 if gap>0 else -1
        if abs(gap)<=TOL:
            decision = 'raw_tie'
        elif min(forward*x for x in opt)<-TOL:
            decision = 'reversed'
        elif min(forward*x for x in (lo,hi))>TOL:
            decision = 'stable'
        else:
            decision = 'unresolved'
        assert label==decision


def main():
    rows = (HERE/'sharing.txt').read_text().splitlines()[1:]
    assert len(rows)==24
    replay = study.base.inputs()
    table = trial.fit(*trial.training())
    seen = set()
    for step in (2,10):
        y = replay[step]
        target = field(study.material(y,'reference'))
        predictions = {}
        for arm,z in dict(forecast(step,y),Replay=y).items():
            for name,surface in [('analytic',study.material(z,'reference')),
                                 ('neural',study.material(z,'neural')),
                                 ('table',trial.table_surface(z,study.IDS,table))]:
                e = field(surface)-target
                predictions['plane',arm,name] = e[:,:,:8]
                predictions['outside',arm,name] = e[:,:,8:]
        for row in rows:
            parts = row.split()
            s,g,f,k = parts[:4]
            if int(s)!=step:
                continue
            first,second = ([(g,'Combined',k),(g,'WeatherFlag',k)] if f=='forecast'
                            else [(g,k,'table'),(g,k,'neural')])
            assert len(parts)==20
            audit(predictions[first],predictions[second],parts)
            seen.add((s,g,f,k))
    assert len(seen)==24
    print('PASS angular check of 264 gaps and bounds, 120 decisions and pure choices')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
