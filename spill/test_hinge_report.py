"""Exercise the table and negative controls with invented inputs only."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np

from audit_hinge import verify
from report_hinge import report
from test_ranking_report import invented


def sensitivity():
    f = np.tile([0.,0.,.5,0.],(164,1))
    perturbed = f.copy()
    perturbed[30,2] = np.nextafter(.5,1.)
    m = np.ones_like(f)
    same = f,f,m
    inputs = {'main':(same,same),'both':(same,(perturbed,f,m))}
    archive = {(g,t+'_'+k):(s,s) for g in ('all','omit30')
               for t in ('continuous','byte') for k,s in (('gated',.5),('base',.21))}
    stream = StringIO()
    with redirect_stdout(stream):
        report(inputs,archive)
    rows = stream.getvalue().splitlines()
    verify(inputs,rows)
    for row in rows[1:13]:
        fields = row.split()
        if fields[:2]==['all','continuous']:
            assert fields[3:]==['2','3','zero','positive','sensitive']
        else:
            assert fields[3:]==['2','2','zero','zero','zero']


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    inputs,archive = invented()
    stream = StringIO()
    with redirect_stdout(stream):
        report(inputs,archive)
    rows = stream.getvalue().splitlines()
    verify(inputs,rows)
    for i,j,token in [(1,3,'99'),(3,7,'wrong'),(14,4,'1'),(19,6,'2'),(37,11,'1')]:
        changed = rows.copy()
        parts = changed[i].split()
        parts[j] = token
        changed[i] = ' '.join(parts)
        try:
            verify(inputs,changed)
        except AssertionError:
            continue
        raise AssertionError('corrupted table accepted')
    sensitivity()
    print('Invented hinge report, one-ulp sensitivity and five corrupted variants checked')
