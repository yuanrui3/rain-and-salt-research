"""Cross-check the forecast paragraph against the public archives."""
from pathlib import Path


def check():
    root = Path(__file__).resolve().parents[1]
    def rows(label):
        return [s.split() for s in (root/'penalties'/('patch-'+label+'.txt')).read_text().splitlines()]
    section = (root/'PAPER.md').read_text().split('**What if the weather is unknown at the save?**')[1].split('**Allowing one mismatch.**')[0]
    balanced, = [x for x in rows('pair') if x[:2]==['8','8']]
    assert balanced[5:]==['1','1','-'] and 'eight bits each' in section
    admitted = [x for x in rows('joint') if x[4]=='admitted']
    assert len(admitted)==32 and all(x[6:9]==['0','1','1'] for x in admitted)
    assert all(round((1+s*1e-8)*255/1.6)==159 for s in (-1,1))
    assert 'depth index 159' in section
    data = rows('reset')
    for n in ('1','60'):
        i, = [j for j,x in enumerate(data) if x[:3]==['switch','1.0',n]]
        x = data[i+7]
        assert x[:9]==['8','0','0','0','0','0','54','0','1']
        assert '10⁻⁸' in section and 'differ by '+x[6] in section
        assert x[11]=='29' and x[14]=='30'
        assert '29 levels on the neural material and 30 on the analytic one' in section
    head = rows('threshold')[0]
    assert head==['range','53','54','18','18'] and 'at least 18 roughness levels' in section
    lines = [x for x in rows('advice') if x[:2]==['window','1024']]
    assert lines[0][2:]==['1','3','2','1','0'] and lines[-1][2:]==['1023','1','1024','10','0']
    assert all(int(x[2])+1==int(x[4]) and x[-1]=='0' for x in lines)
    assert 'w+1 messages' in section and 'ten bits to one' in section


if __name__=='__main__':
    check()
