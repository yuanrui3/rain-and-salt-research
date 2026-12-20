"""Recount every printed comparison from raw records and rational intervals."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
S = 2**64


def read(name):
    return (HERE/name).read_text()


def test():
    doc = read('TransferResults.md')
    archive = {}
    for line in read('admissible.txt').splitlines():
        _,e,x,m,p,*_ = line.split()
        archive[e,x,m] = tuple(tuple(Q(v) for v in pair.split(':')) for pair in p.split(','))
    assert len(set(archive.values())) == 36
    assert sum(len(p)==3 and all(a==b for a,b in p) for p in archive.values()) == 4
    counts,unique,missing = Counter(),{},Counter()
    widths,primary = [],{}
    for line in read('transfer.txt').splitlines():
        model,event,e,x,m,*r = line.split()
        p = archive[e,x,m]
        args = event,model,p
        assert unique.setdefault(args,r[-1]) == r[-1]
        counts[event,model,r[-1]] += 1
        assert r[-1] in ('win','loss','tie')
        for j in (2,7):
            if r[j+2]=='0':
                missing[model,event,j] += 1
            widths.append(Q(int(r[j+1])-int(r[j]),S))
        if (event,e,m)==('Dry','1','levels'):
            a,b,c,d = [Q(int(r[j]),S) for j in (2,3,7,8)]
            primary[model,int(x)] = a-d,b-c
            if model=='neural':
                assert a-d>Q(1,10**9) and int(r[5])>int(r[11])
    assert missing == {('neural','Left',2):22,('neural','Left',7):1}
    assert format(float(max(widths)),'.2e')=='1.92e-05' and '1.92 × 10⁻⁵' in doc
    reduced = Counter((e,m,d) for (e,m,_),d in unique.items())
    for event in ('Dry','Hold','Wash','Left','Right','Clear'):
        cells = [event]
        for model in ('neural','table'):
            for totals in (counts,reduced):
                cells.append(' / '.join(str(totals[event,model,d]) for d in ('win','loss','tie')))
        assert '| '+' | '.join(cells)+' |' in doc
    assert len(primary)==26
    assert sum(primary['table',i][1]<0 for i in range(-6,7))==4
    for x in range(-6,7):
        (a,b), = archive['1',str(x),'levels']
        values = []
        for method in ('neural','table'):
            formatted = {f'{float(v*10**6):+.4f}'.replace('-','−') for v in primary[method,x]}
            assert len(formatted)==1
            values.append(formatted.pop())
        assert f'| [{a}, {b}] | {values[0]} | {values[1]} |' in doc
    chart = ET.fromstring(read('transfer.svg'))
    assert len(chart.findall('{*}circle'))==5
    print('PASS both primary series, sensitivity counts, widths and figure structure')


if __name__=='__main__':
    test()
