"""Check the reported thresholds against both sets of archived certificates."""
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRID = 1048576


def verify(data, diagnostics, report, appendix):
    names = [row.split()[1] for row in (HERE/'inputs.txt').read_text().splitlines()]
    rules = ['floor','zeros','uniform']
    assert len(data)==18 and len(names)==6 and len(diagnostics)==3
    rows = [line.split('|')[1:-1] for line in report.splitlines() if line.startswith('| ')][1:]
    assert len(rows)==6
    solo = []
    parsed = {}
    for j,name in enumerate(names):
        displayed = [name[:-4]]
        for k,rule in enumerate(rules):
            record = data[3*j+k].split()
            assert record[:2]==[name,rule]
            low,high,*flags = map(int,record[2:])
            assert low+1==high and 0<=low<high<=GRID
            assert len(flags)==5 and set(flags)<={0,1}
            if sum(flags[:3])==0:
                solo.append((name,rule))
            for flag,n in zip(flags[3:],(200,100),strict=True):
                assert high*n<=GRID if flag else low*n>=GRID
            parsed[name,rule]=(low,high,flags)
            bound = (D(high)/GRID).quantize(D('0.000001'), rounding=ROUND_CEILING)
            assert D(0)<bound-D(low)/GRID<D('0.000002')
            displayed.append(str(bound))
        assert [v.strip() for v in rows[j]]==displayed
    assert solo==[('mars_hot_5.txt',r) for r in rules]
    assert [parsed[n,'floor'][2][-2:] for n in names]==[[0,1],[0,0]]+[[1,1]]*4
    for other,want in [('zeros',names[:3]),('uniform',names)]:
        assert [n for n in names if parsed[n,'floor'][1]<=parsed[n,other][0]]==want
    for k,rule in enumerate(rules):
        r = diagnostics[k].split()
        assert r[0]==rule and r[-2]=='offset_gap_at_witness' and D(r[-1])>0
        ab,ac,bc,joint,lo,hi=map(int,r[1:7])
        assert joint==parsed['mars_hot_5.txt',rule][0]
        gap = joint-max(ab,ac,bc)
        assert (lo,hi)==(gap-1,gap+1)==((43,45) if k<2 else (41,43))
        if k==0:
            assert max(ab,ac,bc)+1==304 and joint==347
            assert f'{D(r[-1]):.8f} reflectance units' in report
    for claim in ('304/1,048,576','347/1,048,576','43 and 45','41 and 43',
                  '15 of the 18','346 time records','60 visits'):
        assert claim in report
    assert 'all three two-band projections' in appendix and 'could share a direction' in appendix


def run():
    data,diag = [(HERE/file).read_text().splitlines()[1:] for file in ('floors.txt','directions.txt')]
    report = (HERE/'FloorResults.md').read_text()
    part, = [line for line in (HERE.parent/'Appendices.md').read_text().splitlines()
             if '(frost-line/FloorResults.md)' in line]
    verify(data,diag,report,part)
    from floor_figure import figure
    import xml.etree.ElementTree as ET
    svg = (HERE/'floor.svg').read_text()
    assert svg == figure()+'\n'
    markers = ET.fromstring(svg).findall('.//{http://www.w3.org/2000/svg}circle')
    assert [(int(c.get('cx')),int(c.get('cy'))) for c in markers] == [
        (370,145),(455,196),(660,247),(880,298)]
    for change in [(data[1:],diag,report,part),(data,diag[::-1],report,part),
                   (data,diag,report.replace('347/','348/'),part),
                   (data,diag,report.replace('0.009923','0.009924'),part),
                   (data,diag,report,part.replace('could share','could not share'))]:
        try:
            verify(*change)
        except AssertionError:
            continue
        raise AssertionError('fault missed')
    print('PASS 18 brackets, three direction checks, table and five rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
