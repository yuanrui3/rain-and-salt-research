"""Recover only the original matched inputs and errors. No switched scores."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARMS = ('coarse','step60','limit','endpoint','history','schedule','both','main','scaled')
LAYOUT = {'ice_order':(1,1), 'order_2s':(1,1), 'rough_order':(16,1), 'normal_order':(16,3)}
TIMES = ('early','late','average')
TOL = 5.01e-12


def traced():
    # Reuse the published input audit and also record the fields returned
    # by the renderer, without replacing any numerical calculation.
    folder = ROOT/'penalties'
    spec = spec_from_file_location('timing_trace',folder/'trace.py')
    audit = module_from_spec(spec)
    previous = sys.path.copy()
    try:
        sys.path.insert(0,str(folder))
        spec.loader.exec_module(audit)
    finally:
        sys.path[:] = previous
    if Path(audit.study.__file__).resolve() != folder/'study.py':
        raise RuntimeError('wrong study module')
    images = []
    render = audit.study.material
    def capture(frost, gate, mode):
        field = render(frost, gate, mode)
        images.append((mode,field.copy()))
        return field
    with patch.object(audit.study,'material',capture):
        trace = audit.record()
    audit.check(trace,audit.fixture())
    if [k for k,v in images] != ['reference']+['neural']*len(ARMS):
        raise ValueError('material order')
    return trace[2], [v for k,v in images]


def channels(state, surface, finer):
    def thickness(z):
        return np.maximum(0.,-z[...,0])[...,None,None]
    return {'ice_order':thickness(state), 'order_2s':thickness(finer),
            'rough_order':surface[...,3:], 'normal_order':surface[...,:3]}


def validate(data, width):
    if tuple(data) != tuple(LAYOUT):
        raise ValueError('endpoints')
    for name,(sites,components) in LAYOUT.items():
        a = data[name]
        if (a.dtype != np.float64 or a.shape != (164,width,sites,components)
                or not np.isfinite(a).all()):
            raise ValueError('invalid field')
    if width == 4 and not np.array_equal(data['ice_order'],data['order_2s']):
        raise ValueError('changed predictions for finer reference')


def original_rows(text):
    rows = {}
    header = None
    for record in map(str.split,text.splitlines()):
        if not record or record[0] != 'errors':
            continue
        _,method,time,*values = record
        if (method,time) == ('method','time'):
            if header is not None or len(set(values)) != len(values) or not set(LAYOUT)<=set(values):
                raise ValueError('header')
            header = values
            continue
        if not header or (method,time) in rows or len(values) != len(header):
            raise ValueError('row')
        item = dict(zip(header,map(float,values),strict=True))
        if not all(np.isfinite(item[k]) and item[k]>=0 for k in LAYOUT):
            raise ValueError('invalid score')
        rows[method,time] = item
    if set(rows) != {(a,t) for a in ARMS for t in TIMES}:
        raise ValueError('incomplete report')
    return rows


def check_matched(predictions, references, rows):
    validate(references,2)
    if tuple(predictions) != ARMS:
        raise ValueError('method order')
    for arm,data in predictions.items():
        validate(data,4)
        for name,target in references.items():
            q = data[name]
            # Exactly the two checkpoint assignments in the original study.
            wet_error = q[:,::2]-target[:,0:1]
            dry_error = q[:,1::2]-target[:,1:2]
            distances = np.linalg.norm(wet_error-dry_error,axis=3)
            scores = distances.mean(axis=(0,2))
            for t,value in zip(TIMES,(*scores,scores.mean()),strict=True):
                if abs(value-rows[arm,t][name]) > TOL:
                    raise ValueError(f'archived score {arm} {t} {name}')


def load():
    if not __debug__:
        raise SystemExit('Enable assertions')
    records,images = traced()
    ref, fine = records[0][2:]
    references = channels(ref, images[0], fine)
    predictions = {name:channels(q, image, q)
                   for (name,q,_,_),image in zip(records,images[1:],strict=True)}
    rows = original_rows((ROOT/'penalties'/'weather.txt').read_text(encoding='ascii'))
    check_matched(predictions, references, rows)
    for block in (*predictions.values(), references):
        for a in block.values():
            a.flags.writeable = False
    return predictions,references


if __name__ == '__main__':
    load()
    print('PASS original training cells, material order and 108 matched error checks')
