"""Verify published decisions from rounded score tables in decimal arithmetic."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path


def sign(x):
    assert abs(abs(x)-D('1e-9'))>D('2e-15')
    return 'L' if x<-D('1e-9') else 'H' if x>D('1e-9') else 'T'


def audit(root):
    def read(name):
        return iter((root/name).read_text().splitlines())
    source=read('blend-endpoint.txt')
    assert next(source).split()[1]==(root/'shared-blend.txt').read_text().splitlines()[-1].split()[1]
    next(source)
    values={}
    for method,n in product(['coarse','fitted','mix','unit'],['rough','normal']):
        a,b,*v=next(source).split()
        assert (a,b)==(method,n)
        wet,dry,avg,contrast,rms,center,diff=values[a,b]=list(map(D,v))
        assert abs((wet+dry)/2-avg)<=D('1e-16')
        assert abs(rms*rms-center*center-diff*diff/4)<D('1e-18')
        assert avg<=rms and contrast<=diff
    next(source)
    for key,other,n in product(['mix','unit'],['coarse','fitted'],['rough','normal']):
        row=next(source).split()
        assert row[:3]==[key,other,n]
        assert row[3:]==[sign(a-b) for a,b in zip(values[key,n][:4],values[other,n][:4],strict=True)]
        assert ''.join(row[3:])==('HHHL' if other=='coarse' else 'LLLL')
    assert not list(source)
    table=read('endpoint-floor.txt')
    next(table)
    scores={}
    channels=['rough','chord','arc']
    arms=['both','main']
    grid=list(product(range(18024,18040),range(4)))
    keys=[('-','-','coarse')]+[(s,k,a) for (s,k),a in product([(18023,0),*grid],arms)]
    for key,n in product(keys,channels):
        r=next(table).split()
        assert r[:4]==[*map(str,key),n]
        u,v,m=scores[key,n]=list(map(D,r[4:]))
        assert abs((u+v)/2-m)<=D('1e-15')
    next(table)
    for arm in reversed(arms):
        eligible={}
        for n in channels:
            base=scores[keys[0],n]
            eligible[n]=set(grid)
            for j,label in enumerate(['wet','dry','joint']):
                signs=[sign(scores[(s,k,arm),n][j]-base[j]) for s,k in grid]
                if j<2:
                    eligible[n]&={g for g,t in zip(grid,signs,strict=True) if t=='L'}
                assert next(table).split()==[arm,n,label,*[str(signs.count(v)) for v in 'LTH']]
        for n in channels[1:]:
            failures=64-len(eligible[n]&eligible['rough'])
            assert next(table)==f'{arm} {n} joint_failure {failures}'
            assert failures==(60 if arm=='main' else 63)
    assert not list(table)
    text=(root/'BlendEndpoint.md').read_text()
    for n,channel in [('rough','Roughness'),('normal','Normal')]:
        for method,label in [('coarse','Coarse'),('fitted','Fitted'),('mix','Mixture')]:
            a,b,_,c=values[method,n][:4]
            cells=[f'{z*1000000:.3f}' for z in (a,b,c)]
            assert '| '+' | '.join([channel,label,*cells])+' |' in text.splitlines()
    report=(root/'EndpointFloor.md').read_text()
    summary=[line.split() for line in (root/'endpoint-floor.txt').read_text().splitlines()[395:]]
    for arm,label in [('main','Lower'),('both','Higher')]:
        for key,title in [('rough','Roughness'),('arc','Normalized normals')]:
            counts=[r[3] for r in summary if r[:2]==[arm,key] and len(r)==6]
            assert len(counts)==3
            assert '| '+' | '.join([label,title,*counts])+' |' in report.splitlines()
    assert '123 of 128' in report
    assert all(scores[(18027,0,'main'),'rough'][j]>scores[keys[0],'rough'][j] for j in range(2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
