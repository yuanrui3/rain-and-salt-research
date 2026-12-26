"""Keep the publication's capacity, baseline violations and interpretation in sync."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAPER = '**Saving before a heat pulse.**'
GUIDE = '**Can the player change the heat after loading?**'


def integer(raw):
    value = int(raw.replace(',',''))
    assert value>=0 and raw==f'{value:,}'
    return value


def facts(report):
    cap, = re.findall(r'The liquid capacity is ([0-9,]+) records with two bytes per cell\.',report)
    cap = integer(cap)
    assert cap>0 and report.count('No shading errors were evaluated.')==1
    overlay, = re.findall(r'copies yields ([0-9,]+) records for the separate condition',report)
    overlay = integer(overlay)
    rows = [line.split('|')[1:-1] for line in report.splitlines() if line.startswith('|')][2:]
    data = {}
    for key,row in zip(('original','separate','paired'),rows,strict=True):
        label,number,size,fits,peak,violations = [s.strip() for s in row]
        assert label==key
        peak,violations = integer(peak),integer(violations)
        assert (peak>1)==(violations>0)
        assert report.count('First '+key+' violation on the original grid')==int(violations>0)
        if number=='infeasible':
            assert key=='paired' and size=='—' and fits=='no' and violations>0
            assert report.count('The paired condition fails at grid cell ')==1
            data[key] = None,None,violations
        else:
            assert 'The '+key+' condition fails at grid cell ' not in report
            n,b = integer(number),integer(size)
            assert n>0 and b==4*(n-1) and fits==('yes' if n<=cap else 'no')
            data[key] = n,b,violations
    n,b,v = data['original']
    assert v==0 and n<=cap
    separate,_,sv = data['separate']
    paired,cost,pv = data['paired']
    assert n<=separate<=overlay<=2*n-1 and (sv or n==separate)
    assert paired is None or (separate<=paired and (pv or n==paired))
    assert pv>=sv
    return data,cap


def paragraphs(report):
    data,cap = facts(report)
    base = data['original'][0]
    sn,sb,sv = data['separate']
    pn,pb,pv = data['paired']
    if pn is None:
        decision = 'Two distinct changes of the same pair fall inside one grid cell. No partition on this grid satisfies the paired condition.'
        answer = 'Even a boundary at every grid point would fail the paired test.'
    elif pn>cap:
        decision = f'The paired condition needs {pn:,} records and {pb:,} shared bytes, exceeding the {cap:,}-record limit.'
        answer = 'The paired table would need more liquid codes than the two-byte layout allows.'
    else:
        decision = f'The paired condition fits in {pn:,} records and {pb:,} shared bytes, within the {cap:,}-record limit.'
        answer = 'A shared table fits both choices with two bytes per saved cell.'
    paper = (PAPER+' We [tested one optional addition](heat-action/Results.md) of 1/15 mm ice equivalent to the saved heat, clamped at one before cooling. '
             f'The separate condition needs {sn:,} records and {sb:,} shared bytes. '+decision+
             ' These minima enforce restrictions on symbol changes. They do not measure shading error.')
    guide = (GUIDE+' '+answer+
             f' On the original {base:,} intervals, the separate and paired tests found {sv:,} and {pv:,} violating combinations of interval and key, respectively. '
             'The [paired test](../heat-action/Results.md) counts changes in the two outcomes together. '
             'A violation can leave their visible difference unchanged. The test covers one pulse immediately after loading.')
    return paper,guide


def check(report,paper,guide):
    for doc,tag,expected in zip((paper,guide),(PAPER,GUIDE),paragraphs(report)):
        assert doc.count(tag)==1
        assert doc[doc.index(tag):].split('\n\n',1)[0].strip()==expected


if __name__=='__main__':
    text = (ROOT/'heat-action/Results.md').read_text()
    data,cap = facts(text)
    assert cap==45247 and data['original']==(2218,8868,0)
    check(text,(ROOT/'PAPER.md').read_text(),(ROOT/'normal-geometry/RestartGuide.md').read_text())
    print('PASS published heat choice summaries, packing, control and decision')
