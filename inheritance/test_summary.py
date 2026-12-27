"""Construct the archive independently on two invented pairs. No generator access."""
from pathlib import Path
import sys
import numpy as np
from test_trace_check import fixture
from summary import summarize
from verify_summary import verify
from report import render
from check_tables import check
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shelter import check as surface
from transition.cell import advance
from integration.audit import propagate


def invented():
    _,z,e,*_ = fixture('FF','target')
    z[2:] = [.5,0.]
    e[:,:,0] = .2
    e[:,:,1] = .7
    e[:,:,3] = np.where(e[:,:,8]>0,-4.,1.5)
    e[:,3,3] = -.7
    e[:,:,4] = 1.
    e[:,:,5] = .02
    e[:,:,6] = .35
    e[:,:,7] = 4.
    e[:,:,9] = 88.
    e[:,:,10] = .12
    return z,e


def archive(z,e):
    # Deliberately reverse column and row order, add an irrelevant column.
    lines = ['errors method time ice_order ignored ice']
    state = z.copy()
    for j in range(3):
        state = advance(state,e[:,j],10)
    target = np.maximum(0,-advance(state,e[:,3],10)[:,0])
    for step,method in [(60,'step60'),(3600,'coarse')]:
        for label in ('late','early'):
            a,b = e[:,3].copy(),e[:,3].copy()
            if label=='late':
                a[:,2] -= 480
                b[:,2] = 480
            else:
                a[:,2] = 480
                b[:,2] -= 480
            pred = advance(advance(state,a,step),b,step)
            err = np.maximum(0,-pred[:,0])-target
            contrast = abs(err[::2]-err[1::2]).mean()
            lines.append(f'errors {method} {label} {contrast:.11f} 99 {abs(err).mean():.11f}')
    return '\n'.join(lines)+'\n'


def run():
    z,e = invented()
    raw = summarize(surface,advance,propagate,z,e,[0,1,2,3])
    old = archive(z,e)
    rows,decision = verify(raw,old,2,4)
    assert len(rows)==210
    article = render(raw,old,2,4)
    check(raw,article)
    altered = [article.replace('The same 2 previously','The same 3 previously'),
               article.replace('**','?',1)]
    tables = [p for p in article.split('\n\n') if p.startswith('|')]
    for table in tables:
        line = table.splitlines()[2]
        fields = line.split('|')
        fields[-2] = ' 99999 '
        altered.append(article.replace(line,'|'.join(fields),1))
    for draft in altered:
        try:
            check(raw,draft)
        except AssertionError:
            continue
        raise AssertionError('mutated article accepted')
    assert raw==summarize(surface,advance,propagate,z,e,[0,1,2,3])
    def reject(text,original=old):
        try:
            verify(text,original,2,4)
        except ValueError:
            return
        raise AssertionError('corruption accepted')
    def change(prefix,index,value):
        line, = [x for x in raw.splitlines() if x.startswith(prefix+' ')]
        parts = line.split()
        parts[index] = value
        return raw.replace(line,' '.join(parts))
    reject(raw+'extra\n')
    reject(raw.replace('decision '+decision,'decision unknown'))
    reject(raw.replace('scalar 2 3600 4 32','scalar 2 3600 4 24'))
    reject(change('gates 10 60',3,'17'))
    reject(change('counts 2 3600 normal early',-1,'99'))
    reject(change('terms 10 3600 rough late',-3,'4'))
    reject(change('repair 0 3600',-2,'1.0'))
    reject(change('boundary 10 60 ice',-1,'-1'))
    reject(change('errors 10 3600 ice FC',-1,'nan'))
    reject(change('errors 2 3600 normal FF',-2,'0.5'))
    reject(raw,old+old.splitlines()[1]+'\n')
    reject(raw,old.replace('ice_order ignored ice','ignored ice_order ice'))
    reject(raw,old.replace('errors coarse early','errors coarse late'))
    reject(raw,old.replace('errors step60 late','errors step60 early'))
    print('PASS 210 rows, synthetic FC reconstruction, repeated serialization and 21 rejections')


if __name__=='__main__':
    run()
