"""Scalar verification independent of the reconstructed dictionaries and routes."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import group_weight as w


def oracle(arms,rows,g,joint):
    keys = {'shared'} if g==20 else {'shared','physical'}
    if not joint:
        keys = {x['id'] for x in arms[g][0]['views']['left']['anchors']}
    errors = []
    for k in sorted(keys):
        residuals = []
        for side in (0,1):
            candidates = [entry[-1]['raw'] for entry in rows if entry[:3] == (g,k,side)]
            if not candidates:
                return None
            assert len(candidates)==1
            anchor, = [p for p in arms[g][side]['views']['left']['anchors'] if p['id']==k]
            residuals.append(F(candidates[0])-max(0,-F(anchor['heat_mm'])))
        errors.append(abs(residuals[1]-residuals[0]))
    return sum(errors)/len(keys)


def verify():
    arms, frozen = w.setup()
    expected = {
        ('X',True): ((1,F(3,16)),(2,0),F(3,32),F(1,16)),
        ('Y',True): ((1,0),(2,F(1,8)),F(1,16),F(1,12)),
        ('X',False): ((8,F(3,128)),(8,0),F(3,256),F(3,256)),
        ('Y',False): ((8,0),(8,F(1,32)),F(1,64),F(1,64))}
    article = Path(__file__).with_name('GroupWeight.md').read_text()
    for i,label in enumerate(('Group 20, one point','Group 21, two points',
                              'Equal weight per group','Equal weight per joint point')):
        x,y = (expected[n,True][i] for n in ('X','Y'))
        if i<2:
            x,y = x[1],y[1]
        winner = 'X' if x<y else 'Y'
        assert f'| {label} | {x} | {y} | {winner} |' in article
    for name in ('X','Y'):
        rows = w.encode(arms,name)
        assert len(rows)==32
        baseline = w.evaluate(frozen,rows)
        assert w.evaluate(frozen,rows[1::2]+rows[::2]) == baseline
        assert all(r['mae'][1:] == (0.,0.,0.) for r in baseline.values())
        for joint in (True,False):
            assert w.summarize(frozen,baseline,joint)==expected[name,joint]
        counts = Counter()
        for idx in range(33):
            trial = rows[:idx]+rows[idx+1:]
            actual = w.evaluate(frozen,trial)
            for g in (20,21):
                score = actual[g]
                assert score['eligible'] == g-19
                assert score['state_mae']==oracle(arms,trial,g,False)
                direct = oracle(arms,trial,g,True)
                if idx==32 or rows[idx][0]!=g:
                    assert score==baseline[g]
                    assert score['mae'][0]==direct
                    continue
                key = rows[idx][1]
                assert (score['mae'] is not None)==(key=='hidden')
                if score['mae'] is not None:
                    assert direct==score['mae'][0]
                counts[direct is None,score['mae'] is None] += 1
        assert counts == {(True,True):6,(False,True):22,(False,False):4}
        g,k,i,u,value = rows[0]
        for bad in (rows[0],(22,k,i,u,value),(g,'extra',i,u,value),
                    (g,k,2,u,value),(g,k,True,u,value)):
            try:
                w.evaluate(frozen,rows+[bad])
            except ValueError:
                continue
            raise AssertionError('unexpected row accepted')
        try:
            w.evaluate(frozen,[(g,k,i,'m',value)]+rows[1:])
        except ValueError:
            pass
        else:
            raise AssertionError('unit mismatch accepted')
    assert w.setup()[1]==frozen


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    out = StringIO()
    with redirect_stdout(out):
        w.report()
    assert out.getvalue() in Path(__file__).with_name('GroupWeight.md').read_text()
    print(out.getvalue(),end='')
