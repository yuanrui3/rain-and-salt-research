"""Check every plotted link, the twelve table rows and outcome counts."""
from collections import Counter
from decimal import Decimal as D
from xml.etree import ElementTree as ET
from audit_swap import HERE, candidates, evaluate, signed, inputs


def plot_rows():
    pairs,changed = candidates()
    n, = [n for t,m,n in inputs() if t==12 and m=='analytic']
    scores = evaluate(n,pairs,'out')
    colors = {}
    for k,pair in enumerate(pairs,1):
        a = signed(scores['Split'][k]-scores['Direct'][k])
        b = signed(scores['Split'][k]-scores['Cosine'][k])
        assert a and b and min(a,b)<0
        code = '#b74518' if a>0 else '#4c4593' if b>0 else (
            '#73a7a4' if pair in changed else '#d9dedf')
        places = tuple((58+i//13*29,460-i%13*29) for i in pair)
        colors[places] = code
    assert Counter(colors.values())=={'#b74518':7,'#4c4593':1,'#73a7a4':47,'#d9dedf':90}
    return colors


def check(text,svg,raw,expected):
    root = ET.fromstring(svg)
    links = root.findall('.//{*}line')
    def pos(e,k):
        return (int(e.get('x'+k)),int(e.get('y'+k)))
    assert len(links)==145
    assert {(pos(e,'1'),pos(e,'2')):e.get('stroke') for e in links}==expected
    assert {(int(e.get('cx')),int(e.get('cy'))) for e in root.findall('.//{*}circle')}=={
        (58+29*x,460-29*y) for x in range(17) for y in range(13)}
    assert [e.text for e in root.findall('.//{*}text') if e.get('x')=='886']==['7','1','47','90','0']
    head,_,*data = raw.splitlines()
    assert head=='eligible 145 affected 55' and data.pop()=='simultaneous 0'
    records = {}
    for row in data:
        t,m,d,a,b,base,lo,hi,n,new,broken = row.split()
        assert new==broken=='0'
        records[t,m,d,a,b] = (D(base),D(lo),D(hi),int(n))
    assert len(records)==162
    strict = [r for r in records.values() if abs(r[0])>D('1e-15')]
    assert len(strict)==108 and sum(r[-1]==0 for r in strict)==30
    assert '30 of 108 strict comparisons' in text
    assert 'Eight of the 145 eligible exchanges' in text and 'None put it last' in text
    assert '54 ties' in text and 'other 78 comparisons' in text
    table = []
    for t in ('12','8'):
        for d in ('out','in'):
            for a,b in (('Split','Direct'),('Split','Cosine'),('Cosine','Direct')):
                *values,total = records[t,'analytic',d,a,b]
                line = ' | '.join(f'{v*10**6:.4f}'.replace('-','−') for v in values)
                table.append(f'| {t} | {d} | {a} − {b} | {line} | {total} |')
    assert table==[s for s in text.splitlines() if s.startswith(('| 8 |','| 12 |'))]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    args = [(HERE/name).read_text(encoding='utf8') for name in ('Swap.md','swaps.svg','swap.txt')]
    expected = plot_rows()
    paper = HERE.parent/'PAPER.md'
    manuscript = (paper if paper.exists() else HERE.parent/'Manuscript.md').read_text(encoding='utf8')
    paragraph, = [line for line in manuscript.splitlines() if '(hodge/Swap.md)' in line]
    assert '145 exchanges within two-by-two tiles' in paragraph
    assert 'Direct overtook Split in seven cases and Cosine in one' in paragraph
    assert 'No single exchange reversed both decisions' in paragraph
    check(*args,expected)
    for i,original,wrong in [(0,'30 of 108','31 of 108'),(0,'−0.3246','0.3246'),
                             (0,'None put','One put'),(0,'0.7210','0.7211'),
                             (1,'#4c4593','#b74518'),(1,'x1="58"','x1="59"'),
                             (2,'simultaneous 0','simultaneous 1')]:
        bad = args.copy()
        assert original in bad[i]
        bad[i] = bad[i].replace(original,wrong,1)
        try:
            check(*bad,expected)
        except AssertionError:
            continue
        raise AssertionError('unchecked change '+original)
    print('PASS 145 links, 221 sites, twelve rows, aggregate decisions and seven alterations')
