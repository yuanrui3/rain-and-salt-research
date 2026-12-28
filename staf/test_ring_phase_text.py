"""Verify the manuscript against the joint, subset and phase reports."""
from pathlib import Path


def verify(doc,common,sites,all_sites):
    paragraph, = [p for p in doc.split('\n\n') if p.startswith('Weather order posed')]
    grid = [s.split() for s in all_sites.splitlines()[1:-2]]
    assert len(grid)==32
    for lamps,expected in [('4',[]),('5',[1,2,4,6,12,13])]:
        rows = [line for line in grid if line[1]==lamps]
        assert [int(r[0]) for r in rows]==list(range(16))
        assert all(r[5:7]==['1','1'] for r in rows)
        assert float(rows[0][2])>.01 and float(rows[0][3])<.01
        assert (float(rows[0][4])>.01)==(lamps=='5')
        for column in (2,3,4):
            success = [int(r[0]) for r in rows[1:] if float(r[column])>.01]
            assert success==(expected if column!=4 else [])
        summary, = [line.split() for line in common.splitlines()
                    if line.startswith(lamps+' interval ')]
        assert float(summary[2])<.01<float(summary[3])
        assert abs(float(summary[3])-float(rows[0][2]))<6e-11
        forced, = [s.split()[2] for s in sites.splitlines() if s.startswith(lamps+' forced ')]
        assert forced==rows[0][-1]==('9' if lamps=='5' else '1,9')
    for phrase in ('1%','staf/RingJoint.md','staf/RingSubset.md','staf/RingPhase.md',
                   'site 9','other 15 training instances','none with four lamps',
                   'six with five','all six candidates','same history'):
        assert phrase in paragraph


if __name__=='__main__':
    here = Path(__file__).resolve().parent
    args = [(here/f'ring-{n}.txt').read_text() for n in ('joint','subset','phase')]
    paper = (here.parent/'PAPER.md').read_text()
    verify(paper,*args)
    for term in ('site 9','six with five','other 15 training instances'):
        try:
            verify(paper.replace(term,'?'),*args)
        except AssertionError:
            continue
        raise AssertionError('changed claim went undetected')
