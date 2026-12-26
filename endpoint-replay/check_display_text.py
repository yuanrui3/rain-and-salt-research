"""Cross-reference the shared storage and retrospective error-count argument."""
from pathlib import Path
from decimal import Decimal as D
import re
from check_display_report import rows

ROOT = Path(__file__).resolve().parents[1]


def check(paper,display,single,old):
    section = paper.split('**A smaller display table',1)[1].split('####',1)[0]
    common = [line for line in rows(single) if line[1]=='All']
    blended = [line for line in rows(display) if line[1]=='All']
    assert len(common)==len(blended)==2
    assert '2,218 records' in display and '8,868 shared bytes' in display
    assert '88 at −3 °C' in display and '88 of 721 observations' in section
    assert '38,781 unordered pairs' in old and '279 canonical symbols' in old
    separation = re.findall(r'\| (?:First|Second) \| ([0-9.e+-]+) \| 0 \|',old)
    assert len(separation)==2 and 279*278//2==38781
    assert min(map(D,separation))>D('1.69e-6')
    assert min(map(D,separation))/2-D('1e-12')>D('1e-10')
    for i,(a,b) in enumerate(zip(common,blended,strict=True)):
        assert a[0]==b[0] and a[4]==b[5]
        assert abs(2*D(b[3])-D(a[4]))<D('1e-11')
    for a,b in zip(common,blended,strict=True):
        assert f'from {a[4]} to {b[3]}' in section
    assert '245,780 to 8,868 bytes' in section
    guide = Path(__file__).with_name('README.md').read_text()
    assert '| One heat | 30,723 | 245,780 | '+common[0][4]+' | '+common[1][4]+' |' in guide
    assert '| Two endpoint replays | 2,218 | 8,868 | '+blended[0][3]+' | '+blended[1][3]+' |' in guide
    assert 4*(2218-1)==8868 and 4*(2*30723-1)==245780
    assert f'{100*(1-8868/245780):.1f}%' in section


if __name__=='__main__':
    texts = [(ROOT/file).read_text() for file in
             ('PAPER.md','endpoint-replay/Results.md','shading-floor/Results.md',
              'normal-geometry/EffectiveTraceResults.md')]
    check(*texts)
    for j,a,b in [(0,'96.4%','96.5%'),(0,'88 of 721','89 of 721'),
                  (1,'88 at −3','87 at −3'),(3,'1.692718531274e-06','1.6e-11')]:
        damaged = texts.copy()
        damaged[j] = damaged[j].replace(a,b,1)
        try:
            check(*damaged)
        except AssertionError:
            continue
        raise AssertionError('Corrupt display claim accepted')
    print('PASS storage, peak ratios and measured field separation')
