"""Check display errors, byte charges, pooled maxima and comparator provenance."""
from decimal import Decimal as D
from pathlib import Path
import re

EPS = D('1e-12')


def rows(text):
    return [[entry.strip() for entry in line[1:-1].split('|')] for line in text.splitlines()
            if line.startswith(('| Normal chord |','| Roughness |'))]


def check(text,reference):
    records = re.search(r'needs ([\d,]+) records[.,]',text)
    table = re.search(r'use ([\d,]+) shared bytes, ([\d,]+) fewer',text)
    fits = table is not None
    if fits:
        n = int(records[1].replace(',',''))
        size,saved = (int(s.replace(',','')) for s in table.groups())
        assert 1<=n<=45247 and size==4*(n-1) and saved==245780-size
        assert 'two replays' in text and 'No endpoint table' not in text
        counts = re.findall(r'([\d,]+) at −([234]) °C',text)
        assert [t for x,t in counts]==['2','3','4']
        assert all(0<=int(x.replace(',',''))<=721 for x,t in counts)
    else:
        assert 'No endpoint table was evaluated.' in text
        if records:
            assert int(records[1].replace(',',''))>45247
        else:
            collision = re.search(r'joint cuts (\d+) and (\d+) require a split from (\d+) through (\d+)',text)
            assert collision
            j,i,l,h = map(int,collision.groups())
            assert 0<=j<i<243031 and l==h+1
    lines = rows(text)
    assert len(lines)==14
    temps = ['-2','-3','-4','All']
    for c,label in enumerate(('Normal chord','Roughness')):
        data = []
        for t,line in zip(temps,lines[4*c:4*c+4],strict=True):
            name,temp,rad,value,low,high,status = line
            assert [name,temp]==[label,t]
            assert (low,high)==reference[name,t]
            r,l,u = map(D,(rad,low,high))
            assert 0<=r<=u+2*EPS and 0<=l<=u+2*EPS
            if fits:
                e = D(value)
                assert abs(r-e)<=2*EPS and e<=u+2*EPS
                if status=='Below reachable bound':
                    assert l-e>=EPS
                elif status=='Below tested table only':
                    assert l-e<=2*EPS and u-e>=EPS
                else:
                    assert status=='No strict gain shown' and u-e<=2*EPS
            else:
                assert value=='—' and status=='Untested'
                e = D(0)
            data.append((r,e,l,u))
        assert data[-1]==tuple(map(max,zip(*data[:-1],strict=True)))
        for t,line in zip(temps[:3],lines[8+3*c:11+3*c],strict=True):
            name,temp,cut,time,site,a,b = line
            assert [name,temp]==[label,t] and 0<=int(site)<16
            assert 0<=int(cut)<243031 and 0<=int(time)<=7200 and int(time)%10==0
            assert a!=b
            for column in (a,b):
                assert re.fullmatch(r'\(\d+,\d+\)',column)
                assert max(map(int,column[1:-1].split(',')))<=255


if __name__=='__main__':
    folder = Path(__file__).resolve().parent
    source = rows((folder.parent/'shading-floor/Results.md').read_text())
    ref = {(v[0],v[1]):(v[3],v[4]) for v in source if len(v)==7 and v[-1] in ('Agreement','Unresolved')}
    assert len(ref)==8
    check((folder/'Results.md').read_text(),ref)
    print('PASS display report, costs, witnesses and common-heat comparator')
