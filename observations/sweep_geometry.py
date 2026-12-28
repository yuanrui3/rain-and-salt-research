"""Recover sweep geometry from published RMS summaries and check by lamp."""
from pathlib import Path
from hashlib import sha256
from math import sqrt
import runpy
import numpy as np
from cross_clock_table import validate
from cross_clock_core import ARMS, DESIGNS, continue_all, light_bank

HERE = Path(__file__).resolve().parent
PLAN = 'f93c3f58c4af25fff206c67fd8548c72fd3015d5b64eb2bf8cb2da40bff76509'


def recover(ff,rr,fr,rf,average,early):
    """Gram matrix ordered as averaged drift, early difference, late difference."""
    assert all(np.isfinite(v) and v>=0 for v in (ff,rr,fr,rf,average,early))
    a,b,c,d,m,e = (v*v for v in (ff,rr,fr,rf,average,early))
    late = a+b+c+d-4*m-e
    me = (d-c-a+b)/4
    ml = (d-c+a-b)/4
    el = (c+d-a-b)/2
    g = np.array([[m,me,ml],[me,e,el],[ml,el,late]])
    assert np.isfinite(g).all() and np.linalg.eigvalsh(g)[0]>=-1e-15
    return g


def length_cos(g):
    e,l = (sqrt(max(0.,g[i,i])) for i in (1,2))
    return l, g[1,2]/(e*l) if min(e,l)>1e-10 else None


def check(g,actual):
    err = np.max(abs(g-actual))
    assert err<=1e-15
    l,c = length_cos(g)
    ll,cc = length_cos(actual)
    assert abs(l-ll)<=1e-10 and (c is None)==(cc is None)
    if c is not None:
        assert abs(c-cc)<=1e-8
    return err


def direct(light):
    # Form weather-order effects separately for each visit and lamp.
    total = np.zeros((3,3))
    for j,t in enumerate((0,1,3,4)):
        def read(i,k):
            return light[i,:,k,:,j]-light[i,:,k+1,:,j]
        ef,er = read(t,0),read(4-t,0)
        lf,lr = read(t,2),read(4-t,2)
        x = np.stack([(lf-ef+lr-er)/2,ef-er,lf-lr]).reshape(3,-1)
        total += (x@x.T)/x.shape[1]
    return total/4


def audit(lines):
    validate(lines)
    scores = {(p,a,k):tuple(map(float,row)) for p,a,k,*row in
              (line.split() for line in lines[1:49])}
    for p in ('byte','raw'):
        for arm in ARMS:
            ff,rr,fr,rf,avg = (scores[p,arm,k][1] for k in DESIGNS[1:])
            assert abs(ff+rr-fr-rf)<=1e-12 and avg<=(ff+rr)/2+1e-12
    return scores


def main():
    assert __debug__ and sha256((HERE/'SweepGeometryPlan.md').read_bytes()).hexdigest()==PLAN
    scores = audit((HERE/'cross-clock.txt').read_text().splitlines())
    from cross_clock_study import dependencies, recovered
    packing = dependencies()
    weather,gate,_,states = recovered(packing)
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    print('input arm early_rms late_rms cosine crossed_minus_matched_mse max_matrix_residual min_eigenvalue')
    for arm in ARMS:
        bank = continue_all(states[arm],weather,packing.audit.POND.advance)
        for p in ('byte','raw'):
            light = light_bank(bank,np.tile(gate,(1,2)),packing.audit.SURFACE.material,shade,p,'neural')
            early = scores[p,arm,'FR'][2]
            g = recover(*(scores[p,arm,k][0] for k in DESIGNS[1:]),early)
            err = check(g,direct(light))
            late,cos = length_cos(g)
            print(p,arm,f'{early:.10e}',f'{late:.10e}','undefined' if cos is None else f'{cos:.9f}',
                  f'{g[1,2]:.10e}',f'{err:.3e}',f'{np.linalg.eigvalsh(g)[0]:.3e}')
    print('input schedule error_change_millionths main both scaled coarse gap_shift_vs_main vs_scaled vs_coarse')
    for p in ('byte','raw'):
        for k in DESIGNS[1:]:
            delta = {a:1e6*(scores[p,a,k][1]-scores[p,a,'fixed'][1]) for a in ARMS}
            shifts = [delta['both']-delta[a] for a in ('main','scaled','coarse')]
            print(p,k,'change',*(f'{x:.6f}' for x in (*[delta[a] for a in ('main','both','scaled','coarse')],*shifts)))


if __name__=='__main__':
    main()
