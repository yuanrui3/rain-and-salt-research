"""Verify both uniform switches, the six exceptions and printed scales."""
from decimal import Decimal as D
from pathlib import Path
from itertools import product

HERE = Path(__file__).resolve().parent


def verify(lines,text):
    names = dict(A='Assigned',D='Diagonal',F='Full')
    expected = set(product(('2','10'),('plane','outside'),('Replay','Combined','WeatherFlag'),names))
    exceptions = []
    distances = {}
    for row in lines[1:]:
        step,group,method,w,*v = row.split()
        expected.remove((step,group,method,w))
        a,b,g,lo,hi = map(D,v[:5])
        assert g==distances.setdefault((w,group),g)
        assert abs(a-b)<=2*g+D('2e-12')
        assert lo<=min(a,b)<=max(a,b)<=hi
        assert min(map(abs,[a,b,lo,hi]))>D('1e-10')
        assert v[5:7]==[str(1 if x>0 else -1) for x in [a,b]]
        assert v[7]==v[8]
        if w=='F':
            assert a*b>0
        if lo*hi>0:
            assert v[7]=='impossible'
            continue
        assert method!='Replay' and 1<=int(v[7])<=512
        frost='Included' if method=='Combined' else 'Omitted'
        cells=[step+' s',group.title(),frost,names[w],'Yes' if a*b<0 else 'No',v[7]]
        exceptions.append('| '+' | '.join(cells)+' |')
        if w=='F':
            assert cells==['2 s','Outside','Included','Full','No','35']
            for x in (a,b,lo,hi):
                assert f'{x*10**6:+.2f}'.replace('-','−')+' |' in text
    assert not expected and len(exceptions)==6
    assert exceptions==[r for r in text.splitlines() if r.startswith(('| 2 s |','| 10 s |'))]
    assert '35 most influential nights' in text and 'No set of 34 nights sufficed' in text
    assert 'other 30 comparisons' in text and 'all twelve material rankings' in text


if __name__=='__main__':
    verify((HERE/'reference_switch.txt').read_text().splitlines(),(HERE/'CrossReference.md').read_text())
    print('PASS 36 numerical reference rows, weightings and six exceptions')
