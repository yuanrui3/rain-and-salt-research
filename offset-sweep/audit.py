"""Validate decisions, range summaries and joint subset constraints."""
from decimal import Decimal as D
from pathlib import Path


def audit(text):
    lines = text.splitlines()
    assert len(lines)==10
    _,count,_,resolution = lines[0].split()
    assert 1<=int(count)<=1313 and resolution=='1000000'
    data = {}
    for row in lines[2:]:
        name,kind,*values = row.split()
        assert (name,kind) not in data
        pos,tie,neg,limit = map(int,values[4:8])
        assert min(pos,tie,neg)>=0 and pos+tie+neg==10**6
        assert limit=={'all':656,'omit30':652}[name]
        assert values[8:]==['majority' if pos>500000+limit else 'no_majority_established',
                            'reversal' if neg>limit else 'no_reversal_established']
        data[name,kind] = pos,tie,neg
        if kind=='joint':
            assert values[:4]==['NA']*4
            continue
        half,lo,hi,mean = map(D,values[:4])
        assert lo<=half<=hi and lo<=mean<=hi
        tol = D('1e-9')
        assert (lo < -tol)==(neg>0)
        assert (hi > tol)==(pos>0)
        assert neg*lo+pos*tol-tie*tol-D('1e-9') <= mean*10**6
        assert mean*10**6 <= pos*hi-neg*tol+tie*tol+D('1e-9')
    for subset in ('all','omit30'):
        for col in (0,2):
            single = [data[subset,k][col] for k in ('input','normal','rough')]
            assert max(0,sum(single)-2000000)<=data[subset,'joint'][col]<=min(single)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit(Path(__file__).with_name('results.txt').read_text(encoding='ascii'))
    print('PASS 8 offset summaries and joint bounds')
