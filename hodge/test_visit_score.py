"""Exercise the whole comparison on invented controls, including a tied digit."""
from collections import Counter
import numpy as np
from visit_score import evaluate
from test_visit_stream import toy, K


def maps():
    x = toy(12)
    return {2:np.stack((x,x)),3:np.stack((x,toy(9))),
            7:np.stack((toy(4),toy(3))),8:np.stack((toy(2),toy(6))),
            14:np.tile(K,(2,221,1))}


def trial(inputs,decision):
    lines = [row.split() for row in evaluate('analytic',inputs)]
    assert lines[-1]==['primary',decision]
    count = Counter(row[0] for row in lines)
    assert {k:v for k,v in count.items() if k!='half'}==dict(
        primary=1,bytes=8,drift=12,view=32,terminal=16)
    for row in lines:
        if row[0]=='terminal':
            choices = [s for s in lines if s[0]=='half' and s[1:5]==row[1:5]]
            assert len(choices)==int(row[5])
            assert sum(s[-1]!=s[-2] for s in choices)==int(row[6])
        elif row[0]=='bytes':
            assert row[4:]==(['718']*2 if row[2]=='Clear' else ['956']*2)
    return lines


def run():
    inputs = maps()
    rows = trial(inputs,'pass')
    assert any(row[:8]==['half','analytic','Commit','Early','1','0','175','7/2']
               for row in rows)
    reverse = trial({t:a[::-1] for t,a in inputs.items()},'pass')
    for a,b in zip([r for r in rows if r[0]=='drift'],
                   [r for r in reverse if r[0]=='drift'],strict=True):
        assert a[:4]==b[:4] and a[4:]==[b[5],b[4],b[6]]
    same = trial({**inputs,7:inputs[3]},'fail')
    assert all(float(x)==0 for row in same if row[0]=='drift' for x in row[4:])
    common = trial({t:np.stack((v[0],v[0])) for t,v in inputs.items()},'fail')
    assert all(float(row[6])==0 for row in common if row[0]=='drift')
    assert any(float(row[4])>0 for row in common if row[0]=='drift')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS swapped, identical and common-mode controls on invented sequences')
