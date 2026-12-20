"""Exercise both directions of the decision and reject damaged synthetic rows."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from study import report, OFFSETS, PURE, PHASES
from audit_report import parse, controls


def exercise(advantage):
    rng = np.random.default_rng(328)
    scores = rng.uniform(.01,.015,(17,8,4,2,3))
    scores[:,:,3,0,1] = scores[:,:,2,0,1]+advantage
    scores[...,2] = scores[...,1]-4*scores[...,0]
    counts = np.tile([550,500,200,31,30,17],(8,1))
    settings = [(2,u,v) for u,v in OFFSETS]+[(10,0,0)]
    buf = StringIO()
    with redirect_stdout(buf):
        report(settings,counts,scores,np.zeros((17,8,4,2),int))
    old = {(s,p,name):tuple(scores[k,j,i].ravel())
           for s,k in ((2,0),(10,16)) for j,p in enumerate(PHASES) for i,name in enumerate(PURE)}
    text = buf.getvalue()
    expected = (8,1) if advantage<0 else (0,0)
    assert set(parse(text,old).values())=={expected}
    lines = text.splitlines()
    bad = [lines[:-1],lines+['unexpected'],lines[:20]+lines[21:]]
    for index,field,value in [(2,1,'0'), (6,3,'201'), (7,4,'65'),(14,1,'2'),
                              (15,4,'level'),(16,5,'-1'),(17,7,'nan'),
                              (20,11,'-1'),(-1,-1,'12')]:
        row = lines[index].split()
        assert row[field]!=value
        row[field] = value
        bad.append(lines[:index]+[' '.join(row)]+(lines[index+1:] if index!=-1 else []))
    for altered in bad:
        try:
            parse('\n'.join(altered),old)
        except (AssertionError,ValueError,StopIteration):
            continue
        raise AssertionError('damaged table accepted')


if __name__=='__main__':
    assert len(controls())==32
    for change in (-.005,0,.005):
        exercise(change)
    print('PASS three synthetic report directions and 36 corruptions')
