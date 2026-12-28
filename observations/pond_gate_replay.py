"""Distinguish shared masks, predicted masks and an unmasked diagnostic."""
from pathlib import Path
import runpy
import numpy as np
from preview_light import setup,solver,block,surface,close,pond,TIMES,rms,EPS
from pond_blend import light,signed


def gate(q):
    return surface.smooth((surface.packed(q)[...,0]/255-.04)/.90)


def direct(q):
    def cubic(z):
        z = np.clip(z,0,1)
        return 3*z**2-2*z**3
    x = np.maximum(0,-q[...,0])
    code = np.floor(cubic(x/1.25)*255+.5)
    return cubic((code-10.2)/229.5)


def main():
    here = Path(__file__).resolve().parent
    shade = runpy.run_path(str(here.parent/'acquisition/study.py'))['shade']
    archive = (here/'preview-light.txt').read_text().splitlines()
    outputs,e,frozen = setup()
    z,w = pond.generate('train')
    for j in range(4):
        z = pond.advance(z,w[:,j],10)
    ref = z[(w[:,3,2]>=1440)&(w[:,3,2]<3600)]
    close(gate(ref),frozen)
    print('method seconds policy branch_gate_changes active_pairs rms')
    for method,label,a,b in outputs:
        if label!='commit' or method=='limit':
            continue
        for t in TIMES:
            def read(v):
                return solver(0)(v,block(e,t))
            c = read(ref)
            q = np.stack([v[s::2] for v in (read(a),read(b)) for s in (0,1)])
            def duplicate(g):
                return np.stack([g[::2],g[1::2]]*2)
            f = .85*q[...,1]*surface.smooth(surface.mm(q)/1.6)
            for tag,g in [('frozen',duplicate(frozen)),('evolved',duplicate(gate(c))),
                          ('own',gate(q)),('open',np.ones_like(f))]:
                v = signed(light(f,g))
                count = np.any(abs(v)>EPS,axis=(1,2)).sum()
                change = (abs(g[2:]-g[:2])>1e-12).sum()
                if t==120:
                    other = dict(frozen=duplicate(direct(ref)),evolved=duplicate(direct(c)),
                                 own=direct(q),open=np.ones_like(f))[tag]
                    close(g,other)
                    y = shade(surface.material(f,other,'neural'))
                    close(v,(y[2]-y[0])-(y[3]-y[1]))
                    if tag=='frozen':
                        row, = [s.split() for s in archive if s.startswith(method+' commit raw fixed ')]
                        close(rms(v),float(row[4]))
                        assert count==int(row[-1])
                print(method,t,tag,change,count,f'{rms(v):.12f}')


if __name__=='__main__':
    main()
