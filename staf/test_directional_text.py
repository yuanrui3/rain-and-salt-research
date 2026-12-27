"""Tie the directional discussion to both synthetic outputs."""
from pathlib import Path


def verify(paper,directional,axial):
    lead = 'Known lamp strengths still leave a choice'
    section, = [p for p in paper.split('\n\n') if p.startswith(lead)]
    lines = [row.split() for row in directional.splitlines()[1:]]
    assert len(lines)==12
    close = [r for r in lines if r[1]=='closing']
    assert [int(r[0]) for r in close]==[10,100,1000,10000]
    assert all(r[3]=='C' and float(r[5])==1 for r in close)
    ax = [a.split() for a in axial.splitlines()[1:]]
    assert len(ax)==4 and all(a[2]=='C' and a[1]=='E' and a[0]==r[0] for a,r in zip(ax,close))
    assert [float(r[2]) for r in close]==sorted([float(r[2]) for r in close],reverse=True)
    first = '%.5f'%float(close[0][2])
    last = '%.2f'%(1e9*float(close[-1][2]))
    assert f'fell from {first} to {last} × 10⁻⁹ across four settings' in section
    for term in ('staf/Axial.md','staf/Directional.md','prediction variance','provided it is positive',
                 'free scaled normal','fixed visibility','linear observations','relative to the best available choice'):
        assert term in section


if __name__=='__main__':
    here = Path(__file__).resolve().parent
    verify((here.parent/'PAPER.md').read_text(),(here/'directional.txt').read_text(),(here/'axial.txt').read_text())
