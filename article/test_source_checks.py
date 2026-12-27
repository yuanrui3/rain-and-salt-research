"""Check the reader's guide against separate evidence and its limitations."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def verify():
    guide=(ROOT/'README.md').read_text()
    source=(ROOT/'availability/cross_offset.txt').read_text().splitlines()[2:]
    rows=[r.split() for r in source if r.startswith('row ')]
    forecasts=[r for r in rows if r[3]!='Replay']
    assert len(forecasts)==24 and len(rows)==36
    counts=Counter((r[3],r[4]) for r in forecasts)
    assert len(counts)==6 and set(counts.values())=={4}
    assert all(D(r[5])>D('1e-10') for r in forecasts)
    winners=sum(D(r[8])<D('-1e-10') for r in forecasts)
    assert winners==16
    assert f'all {len(forecasts)} forecast comparisons' in guide
    assert f'in {winners} of those same comparisons' in guide
    rows=[r.split() for r in (ROOT/'availability/reference_switch.txt').read_text().splitlines()[1:]]
    full=[r for r in rows if r[3]=='F']
    assert len(full)==12 and all(D(r[4])*D(r[5])>0 for r in full)
    assert len([r for r in full if r[-1]!='impossible'])==1
    assert 'all twelve rankings' in guide
    join=(ROOT/'observability/contact_join.txt').read_text().splitlines()
    assert len(join)==12 and all(r.endswith('False') for r in join[1:])
    missed=sum(r.endswith('True True False') for r in join[1:])
    assert missed==8 and 'eight of eleven deliberately introduced faults' in guide
    for path in ('availability/FullCross.md','availability/CrossOffset.md',
                 'availability/CrossReference.md','observability/ContactJoin.md',
                 'article/ReturnVisit.md','contact/PilotResults.md'):
        assert ']('+path+')' in guide and (ROOT/path).is_file()
    assert 'invented records' in guide and 'nonpublic logs' in guide


if __name__=='__main__':
    verify()
    print('PASS guide to material targets, reference steps and contact records')
