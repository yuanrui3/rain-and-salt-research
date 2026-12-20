"""Tests of the scoring definitions without any contact materials."""
import numpy as np
from lit import decision, scores, signals


def run():
    assert [decision(x) for x in (-2e-12,-1e-12,0,1e-12,2e-12)] == [
        'neural','tie','tie','tie','table']
    images = {}
    for name,point,area in (('target',0,1),('neural',1,3),('table',4,1),('omitted',0,0)):
        for width,level in ((0,point),(5,area)):
            images[name,width] = np.full((15,11,12),float(level))
    rows = list(map(str.split,scores(8,images)))
    for label,wanted in [('point',-15),('reference',-9),('matched',4),('prediction',8)]:
        group = [row for row in rows if row[0]=='group' and row[2]==label]
        assert len(group)==2
        for row in group:
            assert float(row[7])==float(row[9])==float(row[10])==wanted
    assert all(list(map(float,row[3:]))==[18,-5,13] for row in rows if row[0]=='terms')
    normal = np.broadcast_to([0.,0.,1.,.8],(2,17,13,4))
    clip,blank = signals(2,dict.fromkeys(('target','neural','table','omitted'),normal))
    assert len(clip)==4 and not any(v.any() for v in blank.values())
    assert len(list(scores(2,blank)))==58
    print('PASS invented reversal, sign thresholds, terms, leave-one-out and null controls')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
