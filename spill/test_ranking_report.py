"""A small invented design expanded to the report's expected row count."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np

from audit_ranking import verify
from report_ranking import report


def invented():
    mask = np.tile([1,.5,1,.5],(164,1))
    left = np.tile([.5,.25,.75,.5],(164,1))
    right = np.tile([.5,.25,.5,.5],(164,1))
    right[30] = 0.
    inputs = {}
    for label,f in [('main',left),('both',right)]:
        item = (f,np.floor(255*f+.5)/255.,mask)
        inputs[label] = (item,item)
    stored = {}
    for subset in ('all','omit30'):
        for i,tag in enumerate(('continuous','byte')):
            scores = []
            for key in ('main','both'):
                cells = inputs[key][0][i]*mask
                drift = cells @ np.array([-1.,1.,1.,-1.])
                if subset=='omit30':
                    drift = np.delete(drift,30)
                scores.append(np.sqrt(np.mean(drift**2)))
            stored[subset,tag+'_gated'] = scores
            stored[subset,tag+'_base'] = [.42*x for x in scores]
    return inputs,stored


def sensitive():
    # One ulp of change breaks equality only on the alternate path.
    frost = np.tile([0.,0.,.5,0.],(164,1))
    mask = np.ones_like(frost)
    moved = frost.copy()
    moved[30,2] = np.nextafter(.5,1.)
    x,y = (frost,frost,mask),(moved,frost,mask)
    inputs = {'main':(x,x),'both':(x,y)}
    stored = {(g,t+'_'+k):(s,s) for g in ('all','omit30')
              for t in ('continuous','byte') for k,s in (('gated',.5),('base',.21))}
    buf = StringIO()
    with redirect_stdout(buf):
        report(inputs,stored)
    lines = buf.getvalue().splitlines()
    verify(inputs,lines)
    for line in lines[1:9]:
        tokens = line.split()
        sensitive = tokens[0]=='all' and tokens[1]=='continuous'
        assert tokens[3]=='zero'
        assert tokens[5]==('sensitive' if sensitive else 'zero')


def check():
    inputs,stored = invented()
    buf = StringIO()
    with redirect_stdout(buf):
        report(inputs,stored)
    lines = buf.getvalue().splitlines()
    verify(inputs,lines)
    for i,j in ((1,3),(2,5),(6,8),(10,4),(11,5),(17,7),(23,8),(25,10)):
        clone = lines.copy()
        parts = clone[i].split()
        parts[j] = '99'
        clone[i] = ' '.join(parts)
        try:
            verify(inputs,clone)
        except AssertionError:
            continue
        raise AssertionError('accepted corrupted report')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
    sensitive()
    print('Invented reports, one-ulp sensitivity and eight rejected mutations passed')
