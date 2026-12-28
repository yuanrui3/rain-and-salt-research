"""Retrospective checks for the fixed-site interpretation and prose."""
import sys
from pathlib import Path
from math import isclose
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fixed_restart as f

def validate(note):
    x,y=f.scalar(10),f.scalar(12)
    # Reconstruct using scalar column categories only.
    keep={k for k in x if (k[0]<=0 and k[1]>=0 or k[0]>0 and k[1]<0) and x[k][0]>0}
    leave={k for k in x if k[0]<=0 and k[1]<0 and x[k][0]>0}
    enter={k for k in x if k[0]>0 and k[1]>=0 and x[k][0]>0}
    assert (len(keep),len(leave),len(enter))==(37,17,19)
    old,new=keep|leave,keep|enter
    assert len(old)==54 and len(new)==56 and len(old|new)==73
    assert all(y[k][i]<x[k][i]-1e-12 for k in old for i in range(3))
    assert all(y[k][0]==x[k][0]==.5 and y[k][1]<x[k][1]-1e-12 for k in enter)
    assert sum(y[k][2]>x[k][2]+1e-12 for k in enter)==11
    assert sum(y[k][2]<x[k][2]-1e-12 for k in enter)==8
    for i,label in enumerate(['Thickness in mm','Roughness','Normal distance']):
        a,b,c=f.mean(x,old,i),f.mean(y,old,i),f.mean(y,new,i)
        assert b<a<c
        assert f'| {label} | {a:.6f} | {b:.6f} | {c:.6f} |' in note
        assert isclose(54*b,37*f.mean(y,keep,i),abs_tol=1e-12,rel_tol=0)
        assert isclose(56*c,54*b+19*f.mean(y,enter,i),abs_tol=1e-12,rel_tol=0)
    for g in [keep,old|new]:
        assert f'from {f.mean(x,g,2):.6f} to {f.mean(y,g,2):.6f}' in note
    assert f'{f.mean(y,enter,2):.6f}' in note
    assert f'{f.mean(y,enter,2)-f.mean(x,enter,2):.6f}' in note
    assert 'rises at 11 and falls at eight' in note

if __name__=='__main__':
    note=Path(__file__).with_name('FixedRestart.md').read_text()
    validate(note)
    for field in ('0.006396','0.009335','0.029672','0.000353','rises at 11'):
        try:
            validate(note.replace(field,'wrong'))
        except AssertionError:
            continue
        raise AssertionError(field)
    print('PASS original cohort, entrants, exits, union, five text controls')
