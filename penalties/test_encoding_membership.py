"""Check membership from scalar site errors keyed by initial states and weather."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import numpy as np
import encoding_membership as em
from test_membership import scores


def check():
    z,w = em.M.replay.fixture()
    lookup = {(a.tobytes(),b.tobytes()):i for i,(a,b) in enumerate(
              zip(z.reshape(164,2,-1),w.reshape(164,2,-1),strict=True))}
    assert len(lookup)==164
    found = {}
    def oracle(labels,fields,ref,t,pred,enc,cond):
        keyed = {}
        for (_,a,b),expected in reversed(list(labels.items())):
            i = lookup[a,b]
            vals = []
            for arm in ('main','both'):
                q,field = fields[arm]
                vals.append(scores(q[i],ref[i],field[i],t[i]))
            changes = [v-u for u,v in zip(*vals,strict=True)]
            assert all(np.isfinite(changes))
            calculated = ''.join('H' if x>1e-9 else 'L' if x< -1e-9 else 'T'
                                 for x in changes)
            assert calculated==expected
            keyed[a,b] = max(changes[:2]) < -1e-9 and min(changes[2:]) > 1e-9
        assert keyed.keys()==lookup.keys()
        found[pred,enc,cond] = keyed
    result = em.evaluate(oracle)
    assert len(found)==16
    base = found['byte','byte',('neural','reference')]
    for pred,enc,stats in em.summary(result):
        actual = [[0,0,0] for _ in range(6)]
        for key in lookup:
            flags = [found[pred,enc,c][key] for c in
                     product(('neural','analytic'),('reference','predicted'))]
            for entry,hit in zip(actual,flags+[all(flags),any(flags)],strict=True):
                if hit:
                    entry[0]+=1
                    entry[1 if base[key] else 2]+=1
        assert list(map(tuple,actual))==stats
    return result


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    result = check()
    output = StringIO()
    with redirect_stdout(output):
        em.report(result)
    here = Path(__file__).resolve().parent
    assert (here/'encoding_membership.txt').read_text()==output.getvalue()
    table = (here/'EncodingMembership.md').read_text().splitlines()
    for line in output.getvalue().splitlines()[:4]:
        pred,enc,*values = line.split()
        row = '| '+' | '.join([pred.title(),enc.title(),*values])+' |'
        assert table.count(row)==1
    assert len(result)*164*6==15744
    print('PASS 15744 directions and four encoding combinations')
