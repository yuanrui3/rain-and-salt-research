"""Independent decimal checks of the printed results, article and drift anchors."""
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).parent


def check(raw,article,archives):
    lines = iter(raw.splitlines())
    assert next(lines)=='group channel method level history schedule interaction endpoint contrast drift'
    eps = D('1e-15')
    margin = D('1e-14')
    sections = article.split('\n### ')[1:]
    assert len(sections)==4
    for g,n in [('all',6906894),('one',94178)]:
        assert next(lines)==f'cases {g} {n}'
        assert article.count(f'({n:,})')==1
        for channel in ['normal','roughness']:
            section = sections.pop(0)
            assert section.startswith(channel.capitalize()+'\n')
            published = [r.split('|')[1:-1] for r in section.splitlines()
                         if r.startswith(('| Network |','| Table |','| Table minus network |'))]
            assert len(published)==6
            scores = []
            for j,(method,label) in enumerate([('neural','Network'),('lookup','Table'),('difference','Table minus network')]):
                cols = next(lines).split()
                assert cols[:3]==[g,channel,method] and len(cols)==10
                v = list(map(D,cols[3:]))
                scores.append(v)
                assert all(x.is_finite() for x in v)
                assert abs(sum(v[:4])-v[4])<=eps
                assert abs(4*(v[1]+v[3])-v[5])<=eps
                assert abs(16*v[3]-v[6])<=eps
                if g=='all':
                    assert abs(v[1]-v[2])<=eps
                for row,values in [(published[j],v[4:]),(published[j+3],v[:4])]:
                    assert row[0].strip()==label
                    for x,y in zip(values,row[1:],strict=True):
                        shown = D(y.strip())
                        assert abs(x-shown)<=abs(x)*D('5.01e-8')
                if j<2:
                    assert min(v)>=0
                    ref, = [s.split() for s in archives[method].splitlines()
                            if s.startswith(method+' error '+channel+' ')]
                    assert abs(v[6].sqrt()-D(ref[3 if g=='all' else 5]))<=D('1e-10')
            a,b,delta = scores
            assert all(abs(y-x-z)<=eps for x,y,z in zip(a,b,delta,strict=True))
            def winner(x):
                return 'table' if x< -margin else 'network' if x>margin else 'tie'
            p,q = winner(delta[4]),winner(delta[6])
            if 'tie' in (p,q):
                rule = 'tie'
                message = 'At least one measure ties within tolerance.'
            elif p==q:
                rule = p+' both'
                message = f'The {p} wins on both measures.'
            else:
                rule = f'{p} endpoints, {q} drift'
                message = f'The {p} wins on endpoints and the {q} wins on drift.'
            assert next(lines)==f'decision {g} {channel} {rule}'
            assert message in section
            if g=='all' and channel=='normal':
                first = article.splitlines()[2]
                if rule=='tie':
                    assert 'did not establish a strict reversal' in first
                elif p==q:
                    assert f'The {p} had smaller error on both measures.' in first
                else:
                    assert f'The {p} had smaller endpoint error.' in first
                    assert f'The {q} had smaller error in the change of contrasts.' in first
    assert not list(lines)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    archives = {m:(ROOT.parent/'penalties'/file).read_text()
                for m,file in [('neural','codes.txt'),('lookup','table.txt')]}
    check((ROOT/'results.txt').read_text(),(ROOT/'Results.md').read_text(),archives)
    print('PASS printed energies, directions and drift anchors')
