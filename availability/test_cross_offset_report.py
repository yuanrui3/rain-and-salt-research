"""Audit the reported target trade-offs using decimal arithmetic."""
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def show(v):
    return f'{v*10**6:.2f}'.replace('-', '−')


def verify(rows,text):
    changes = {}
    records = {}
    weights = []
    for line in rows[2:]:
        kind,step,group,state,*fields = line.split()
        key = step,group,state
        if kind=='change':
            assert key not in changes
            changes[key] = fields
            continue
        assert kind=='row'
        label = fields[0]
        b,n,l,t = map(D,fields[1:5])
        assert abs(t-(b-n+l)) <= D('2.1e-12')
        assert min(n,l)>=0 and b>D('1e-10') and abs(t)>D('1e-10')
        assert fields[5:8]==['1','1' if t>0 else '-1',str(int(t>0))]
        if state=='Replay':
            assert n==l==0 and b==t
        if t<0:
            w = D(fields[8])
            assert 0<w<1 and abs((1-w)*b+w*t)<=D('1e-12')
            weights.append(w)
        else:
            assert fields[8]=='-'
        assert (*key,label) not in records
        records[*key,label] = b,n,l,t
        if key==('2','plane','WeatherFlag'):
            name = dict(A='Original assignment',D='Four original pairs',F='All 16 combinations')[label]
            assert '| '+' | '.join([name,*map(show,(b,n,l,t))])+' |' in text
            if label=='F':
                assert f'w = {w:.6f}' in text
    assert len(records)==36 and len(changes)==12 and len(weights)==16
    assert 'won 16 of those same comparisons' in text and 'all 24 forecast comparisons' in text
    assert f'{min(weights):.6f} to {max(weights):.6f}' in text
    for key,fields in changes.items():
        a = records[*key,'A']
        f = records[*key,'F']
        diff = f[0]-a[0],f[2]-f[1]-a[2]+a[1],f[3]-a[3]
        for value,reference in zip(map(D,fields[:3]),diff,strict=True):
            assert abs(value-reference)<=D('3e-12')
        assert fields[3:]==['0',str(int(a[3]*f[3]<0))]
        assert (a[3]*f[3]<0)==(key[1:]==('plane','WeatherFlag'))
        if key==('2','plane','WeatherFlag'):
            assert all(show(abs(v)) in text for v in diff[:2])


if __name__=='__main__':
    verify((HERE/'cross_offset.txt').read_text().splitlines(),(HERE/'CrossOffset.md').read_text())
    print('PASS reported comparisons and score mixture thresholds')
