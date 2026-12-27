"""Audit mixture certificates, counts and common coefficient witness."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path


def audit(root):
    rows=iter((root/'blend.txt').read_text().splitlines())
    assert next(rows).endswith('common dual local a coarse common_local')
    roles=['both','main']
    names=['ice','normal','rough']
    domains=[(18023,0),*product(range(18024,18040),range(4))]
    data={}
    references={}
    for (s,k),arm,n in product(domains,roles,names):
        row=next(rows).split()
        assert row[:4]==[str(s),str(k),arm,n]
        full,mid,common,dual,local,a,c=map(D,row[4:-1])
        assert D(0)<=a<=D(1)
        assert 0<=local<=common+D('1e-13') and common<=mid+D('1e-13')<=full+D('2e-13')
        assert -D('1e-14')<=common-dual<=D('1.001e-11')
        assert references.setdefault(n,c)==c
        def compare(x):
            assert abs(abs(x-c)-D('1e-9'))>D('1e-13')
            return 'L' if x<c-D('1e-9') else 'H' if x>c+D('1e-9') else 'T'
        assert compare(common)==compare(dual)
        code=compare(dual)+compare(local)
        assert code==row[-1]
        data[s,k,arm,n]=code
    labels=next(rows).split()[2:]
    assert labels==['LL','TL','TT','HL','HT','HH']
    for arm,n in product(['main','both'],['ice','rough','normal']):
        values=[data[s,k,arm,n] for s,k in domains[1:]]
        assert next(rows).split()==[arm,n,*map(str,[values.count(v) for v in labels])]
    assert not list(rows)
    text=(root/'Blend.md').read_text()
    for a,label in [('main','Lower'),('both','Higher')]:
        for name,title in [('ice','Thickness'),('rough','Roughness'),('normal','Normal')]:
            codes=[data[s,k,a,name] for s,k in domains[1:]]
            assert set(codes)<=set(['LL','HL','HH'])
            values=[str(codes.count(v)) for v in ['LL','HL','HH']]
            assert '| '+' | '.join([label,title,*values])+' |' in text.splitlines()
            assert data[18023,0,a,name]==('HH' if name=='ice' else 'HL')
    feasible=[(s,k,arm) for (s,k),arm in product(domains,roles)
              if all(data[s,k,arm,n][0]=='L' for n in ['rough','normal'])]
    assert feasible==[(18027,0,'main')]
    report=(root/'shared-blend.txt').read_text().splitlines()
    assert report[:2]==['screened 130 survive 1','fit 18027 0 main']
    bounds=[]
    for name,r in zip(['rough','normal'],report[2:4],strict=True):
        assert r.split()[0]==name
        l,a,b,h=map(D,r.split()[-4:])
        assert 0<=l<=a<h<=b<=1 and max(a-l,b-h)<D('1e-10')
        bounds.append((a,h))
    grid=[i for i in range(1001) if all(a<=D(i)/1000<=h for a,h in bounds)]
    assert grid==list(range(902,963)) and report[4]=='grid 61 902 962'
    w,r,n=map(D,report[5].split()[1:])
    assert all(a<w<h for a,h in bounds)
    assert f'{w:.2%}' in text
    for score in (r,n,references['rough'],references['normal']):
        assert f'{score:.9f}' in text
    assert r<references['rough']-D('1e-9') and n<references['normal']-D('1e-9')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
