"""Independent last-digit arithmetic and error injections for the subdivision archive."""
from itertools import product
from pathlib import Path
from support_mix import bounds,load,report,intersect

HERE = Path(__file__).resolve().parent


def integer(s):
    whole,frac = s.split('.')
    assert len(frac)==9
    return int(whole)*10**9+int(frac)


def verify(text):
    data = load(text)
    common,washout = text.split('washout pairs')
    for section,both,one in [(common,280,42),(washout,0,0)]:
        rows = [r.split() for r in section.splitlines() if len(r.split())==6
                and r.split()[2] in ('roughness','normal')]
        assert len(rows)==20
        for method,n,field,total,x,y in rows:
            if both:
                # Radius of the weighted discrepancy interval in half-units.
                z=512*integer(total)-both*integer(x)-one*integer(y)
                assert 2*abs(z)<=512+both+one
            else:
                assert (integer(total),x,y)==(0,'NA','NA')
    for n,field in product(('1','8'),('roughness','normal')):
        differences=[integer(data['learned',n,field][i])-integer(data['coarse',n,field][i])
                     for i in (1,2)]
        lo,hi,label,limiting = bounds(data,n,field)
        corners=[2*v+a-b for v,a,b in product(differences,(-1,1),(-1,1))]
        assert min(corners)==2*lo*10**9 and max(corners)==2*hi*10**9
        assert all(v<0 if n=='1' else v>0 for v in corners)
        assert label==('lower' if n=='1' else 'higher')
        assert abs(differences[0])>abs(differences[1]) and limiting=='one'
        for a in range(33):
            for b in range(33-a):
                v = a*differences[0]+b*differences[1]
                assert (v==0 if a+b==0 else v+a+b<0 if n=='1' else v-a-b>0)


def fixtures():
    intersect('0.000000000',('0.000000001','NA'),(1,0),1)
    for x,y in [('0.000000002','NA'),('NA','NA'),('0.000000000','0.000000000')]:
        try:
            intersect('0.000000000',(x,y),(1,0),1)
        except ValueError:
            continue
        raise AssertionError((x,y))
    trial = {('learned','1','roughness'):('0','0.000000003','0.000000002'),
             ('coarse','1','roughness'):('0','0.000000002','0.000000001')}
    assert bounds(trial,'1','roughness')[2]=='open'


if __name__=='__main__':
    text=(HERE/'results.txt').read_text()
    fixtures()
    verify(text)
    article=(HERE/'SupportMix.md').read_text()
    assert [s for s in article.splitlines() if s.startswith('| ')][1:]==list(report(text))
    assert 'only closed pairs' in article and 'within each group' in article
    print('PASS 40 means, four boxes, 2244 mixture checks, missingness and equality')
