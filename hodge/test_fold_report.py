"""Cross-check the chart and tables using the original per-record counts."""
from xml.etree.ElementTree import fromstring
from fold_figure import draw
from fold_table import HERE,parse,table


def check(lines,svg,text):
    records = parse(lines)
    primary,tables = table(records)
    assert svg==draw(records)+'\n'
    assert all(text.count(t)==1 for t in tables)
    assert sum(s.startswith('|') for s in text.splitlines())==113
    plot = fromstring(svg)
    active = [int((int(box.get('y'))-121)/44) for box in plot.findall('.//{*}rect')
              if box.get('width')=='956']
    bars = [int(box.get('width')) for box in plot.findall('.//{*}rect') if box.get('height')=='6']
    labels = [el.text for el in plot.findall('.//{*}text') if el.get('font-size')=='16' and
              el.get('text-anchor')=='middle']
    visits = sorted(([int(row[0]),*map(int,row[5:9])] for row in map(str.split,lines[1:])
                     if row[1:5]==['analytic','Split','out','Linear']))
    assert len(visits)==9 and [visits[i][0] for i in active]==[3,7,8,10]
    assert bars==[v for _,i,_,b,z in visits for v in (i,z,b)]==list(map(int,labels))
    totals = tuple(sum(visits[i][j] for i in active) for j in range(1,5))
    assert primary[3:7]==totals
    decision = totals[2]<min(totals[0],totals[3])
    assert text.count('The primary test passed.')==int(decision)
    assert text.count('The primary test failed.')==int(not decision)
    assert all(tag not in text for tag in 'TITLE FINDING PRIMARY VISITS CONTROL TOTALS WINS COUNTS'.split())
    return totals


if __name__=='__main__':
    def read(name):
        return (HERE/name).read_text()
    costs = check(read('fold.txt').splitlines(),read('fold.svg'),read('FoldResults.md'))
    print('PASS 27 plotted values, four tables and primary costs',costs)
