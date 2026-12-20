"""Invented records isolate the shape, ordering and averaging checks."""
from copy import deepcopy

import numpy as np

from inputs import ARMS, TIMES, LAYOUT, check_matched, original_rows, validate


def raises(label, fn, *args):
    try:
        fn(*args)
    except ValueError as e:
        if not str(e).startswith(label):
            raise
    else:
        raise AssertionError('missed '+label)


def arrays(n):
    return {key:np.zeros((164,n,p,c)) for key,(p,c) in LAYOUT.items()}


def run():
    ref = arrays(2)
    ref['order_2s'][:,0] = 1.
    predictions = {a:arrays(4) for a in ARMS}
    data = predictions['main']
    for k in ('ice_order','order_2s'):
        data[k][:,0] = 3.
        data[k][:,3] = 5.
    data['normal_order'][:,0,:8] = (.3,-.4,0)
    data['normal_order'][:,0,8:] = (-.3,.4,0)
    data['rough_order'][:,2,:4] = .75
    lines = ['errors method time ice_order order_2s rough_order normal_order']
    for method in ARMS:
        for t,values in zip(TIMES,[(3,2,0,.5),(5,6,.1875,0),(4,4,.09375,.25)],strict=True):
            scores = values if method=='main' else (0,1,0,0)
            lines.append('errors '+method+' '+t+' '+' '.join(map(str,scores)))
    source = '\n'.join(lines)
    rows = original_rows(source)
    check_matched(predictions,ref,rows)
    raises('incomplete report',original_rows,'\n'.join(lines[:-1]))
    raises('row',original_rows,source+'\n'+lines[-1])
    raises('header',original_rows,source.replace('order_2s','ice_order'))
    raises('invalid score',original_rows,source.replace('3 2 0 0.5','3 nan 0 0.5'))
    raises('method order',check_matched,dict(reversed(predictions.items())),ref,rows)
    for column in LAYOUT:
        corrupted = deepcopy(rows)
        corrupted['main','average'][column] += 1e-11
        raises('archived score',check_matched,predictions,ref,corrupted)
    for fault in ('missing sites','invalid values','wrong dtype','finer changes output'):
        wrong = deepcopy(data)
        if fault == 'missing sites':
            wrong['normal_order'] = wrong['normal_order'][:,:,:8]
        if fault == 'invalid values':
            wrong['normal_order'][0,0,0,0] = np.nan
        if fault == 'wrong dtype':
            wrong['ice_order'] = wrong['ice_order'].astype('f')
        if fault == 'finer changes output':
            wrong['order_2s'][0,1] = 2.
        raises('changed predictions' if fault=='finer changes output' else 'invalid field',
               validate, wrong, 4)
    for k in LAYOUT:
        data[k] = data[k][:,[2,3,0,1]]
    raises('archived score',check_matched,predictions,ref,rows)
    print('PASS invented endpoint arrays and 14 rejected faults')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
