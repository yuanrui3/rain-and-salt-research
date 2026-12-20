"""Synthetic report controls with a constant function and an invented network."""
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import numpy as np
import audit_response as audit
import report_response as report


def fake_model():
    return {'w1':np.ones((9,2)),'w2':np.array([[1.,-1.],[-1.,1.]]),
            'w3':np.ones((2,3))}


def flat(*args):
    return (0.,0.,1.,.09)


def vector(xy,*args):
    return np.tile(flat(),(len(xy),1))


def variable(learned,u,v,x):
    t = .05*x*(u-v)
    return (np.sin(t),0.,np.cos(t),.09+.15*x*u)


def varied(xy,f,phase,mask,w,mode):
    if mask==0:
        return vector(xy)
    return np.array([variable(mode=='neural',u,v,q)
                     for (u,v),q in zip(xy,f,strict=True)])


def checks(scalar,batch):
    buf = StringIO()
    with patch.object(report,'load_model',fake_model), patch.object(audit,'load_model',fake_model), \
         patch.object(report,'sample',scalar), patch.object(audit,'sample',scalar), \
         patch.object(report,'evaluate',batch):
        with redirect_stdout(buf):
            report.report()
        rows = buf.getvalue().splitlines()
        audit.audit(rows)
        for ix,field in [(1,1),(6,3),(8,6),(13,7),(25,10),(-1,1)]:
            edited = rows.copy()
            tokens = rows[ix].split()
            tokens[field] = '999'
            edited[ix] = ' '.join(tokens)
            try:
                audit.audit(edited)
            except AssertionError:
                continue
            raise AssertionError('accepted a corrupted report')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    checks(flat,vector)
    checks(variable,varied)
    print('Two invented response fixtures and twelve rejected edits passed')
