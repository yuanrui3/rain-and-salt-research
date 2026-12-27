"""Check the transfer and secondary search against rounded records."""
from decimal import Decimal as D
from pathlib import Path


def audit(root):
    def rows(name):
        return [r.split() for r in (root/name).read_text().splitlines()]
    raw=rows('witness-coverage.txt')
    assert raw[0]==['changed','fit','121','98']
    assert raw[3]==['changed','coarse','3','0']
    values={(r[0],r[1]):list(map(D,r[2:])) for r in raw[6:12]}
    assert values['coarse','fixed']==values['coarse','predicted']
    assert len(raw[13:])==8
    for label,g,b,*v in raw[13:]:
        delta=[x-y for x,y in zip(values['coarse',b],values[label,g],strict=True)]
        assert abs(min(delta)-D(v[-1]))<D('2e-16')
        assert v[:-1]==['L' if z>D('1e-9') else 'H' if z< -D('1e-9') else 'T' for z in delta]
        assert ''.join(v[:-1])==('LLLLLL' if g=='fixed' else 'LLHLLH')
    new=rows('coverage-feasible-registered.txt')
    assert new[0][0]=='pass'
    text=(root/'WitnessCoverage.md').read_text()
    for name,v in [('Coarse, either coverage',values['coarse','fixed']),
                   ('Saved bytes, reference coverage',values['byte','fixed']),
                   ('Saved bytes, predicted coverage',values['byte','predicted']),
                   ('New bytes, predicted coverage',list(map(D,new[-1][1:7])))]:
        assert '| '+name+' | '+' | '.join(f'{x*1000000:.3f}' for x in v)+' |' in text.splitlines()
    for line in new[-2:]:
        margins=[x-D(y)-D('1e-9') for x,y in zip(values['coarse','predicted'],line[1:7],strict=True)]
        assert min(margins)>D('1e-11') and abs(min(margins)-D(line[-1]))<D('2e-16')
    for r in rows('coverage-bridge.txt'):
        start=51 if r[0]=='original' else 52
        if r[1]=='first':
            assert int(r[2])==start
            assert all(x-D(y)>D('1.01e-9') for x,y in zip(values['coarse',r[3]],r[4:],strict=True))
        else:
            indices=list(map(int,r[3].split(',')))
            assert len(indices)==int(r[2])
            assert indices==list(range(0 if r[1]=='fixed' else start,101))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
