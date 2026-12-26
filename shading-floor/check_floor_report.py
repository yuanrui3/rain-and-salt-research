"""Check the printed decisions and extremum provenance using decimal arithmetic."""
from decimal import Decimal
from pathlib import Path
import re

EPS = Decimal('1e-12')


def check(text):
    sections = re.findall(r'(?m)(?:^\|.*\|\n)+',text)
    summary,sources,lower,upper = [
        [[v.strip() for v in line[1:-1].split('|')] for line in block.splitlines()[2:]]
        for block in sections]
    assert list(map(len,(summary,sources,lower,upper)))==[8,2,12,6]
    channels = ['Normal chord','Roughness']
    temps = ['-2','-3','-4']
    for i,channel in enumerate(channels):
        rows = {}
        for temp,line in zip([*temps,'All'],summary[4*i:4*i+4],strict=True):
            name,t,h,r,u,g,label = line
            assert (name,t)==(channel,temp)
            assert all(re.fullmatch(r'[0-9]\.[0-9]{12}',s) for s in (h,r,u,g))
            half,reachable,table,gap = map(Decimal,(h,r,u,g))
            assert 0<=half<=reachable+EPS and reachable<=table+2*EPS
            assert table<=2-i
            if label=='Agreement':
                assert gap==0 and abs(table-reachable)<=2*EPS
            else:
                assert label=='Unresolved' and gap>=EPS and abs(table-reachable-gap)<=EPS
            rows[temp]=(half,reachable,table)
        assert rows['All']==tuple(map(max,zip(*(rows[t] for t in temps),strict=True)))
        name,*origin = sources[i]
        assert name==channel and len(origin)==3
        for j,t in enumerate(origin):
            assert t in temps and rows[t][j]==rows['All'][j]
    def validate(name,t,time,a,b):
        assert name in channels and t in temps
        assert 0<=int(time)<=7200 and int(time)%10==0
        for pair in (a,b):
            assert re.fullmatch(r'\(\d+,\d+\)',pair)
            assert max(map(int,pair[1:-1].split(',')))<=255
    expected = [(c,t) for c in channels for t in temps]
    assert [row[:3] for row in lower]==[[c,t,k] for c,t in expected for k in ('Half','Reachable')]
    for name,t,kind,index,time,a,b,center,count in lower:
        validate(name,t,time,a,b)
        validate(name,t,time,center,b)
        assert a!=b and int(index)>=0 and int(count)>=len({a,b,center})
    assert [tuple(row[:2]) for row in upper]==expected
    for name,t,segment,time,site,a,b in upper:
        validate(name,t,time,a,b)
        assert int(segment)>=0 and 0<=int(site)<16


if __name__=='__main__':
    check(Path(__file__).with_name('Results.md').read_text())
    print('PASS printed bounds, decisions and witnesses')
