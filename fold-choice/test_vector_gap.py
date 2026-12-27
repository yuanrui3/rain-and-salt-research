"""Independent decimal reconstruction of scores and ranking counts."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path


def sign(x):
    assert abs(abs(x)-D('1e-9'))>D('1e-14')
    return int(x>D('1e-9'))-int(x<-D('1e-9'))


def audit(root):
    data=iter((root/'vector-gap.txt').read_text().splitlines())
    fields='error midpoint half excess remainder'.split()
    assert next(data).split()==['seed','partition','arm','channel',*fields]
    names=['rough','normal']
    arms=['main','both']
    grid=list(product(range(18024,18040),range(4)))
    rows={}
    for s,k in [('-','-'),(18023,0),*grid]:
        for arm,name in product(['coarse'] if s=='-' else arms,names):
            row=next(data).split()
            assert row[:4]==[str(s),str(k),arm,name]
            vals=rows[s,k,arm,name]=list(map(D,row[4:]))
            e,m,h,x,r=vals
            assert min(vals)>=-D('1e-14') and abs(e-m-x-r)<=D('2.1e-14')
            assert e>=max(m,h)-D('1e-14') and x>=h-m-D('2e-14')
            assert e<=m+h+D('2e-14')
            if name=='rough':
                assert abs(r)<=D('1e-14')
            if arm=='coarse':
                assert e==m and h==0
    assert next(data)=='channel comparison lower tied higher'
    winners={arm:set(grid) for arm in arms}
    for name in names:
        def counts(label,values):
            signs=list(map(sign,values))
            assert next(data).split()==[name,label,*[str(signs.count(i)) for i in (-1,0,1)]]
            return signs
        ref=rows['-','-','coarse',name][0]
        for arm in arms:
            for j in (0,1):
                signs=counts(arm+'_'+fields[j]+'_vs_coarse',
                             [rows[s,k,arm,name][j]-ref for s,k in grid])
                if j==0:
                    winners[arm]&={key for key,v in zip(grid,signs,strict=True) if v==-1}
        columns=[counts(label,[rows[s,k,'both',name][j]-rows[s,k,'main',name][j]
                               for s,k in grid]) for j,label in enumerate(fields)]
        flips=sum(a*b<0 for a,b in zip(*columns[:2],strict=True))
        assert next(data)==f'{name} opposite {flips}'
    for arm in arms:
        assert next(data)==f'{arm} below_both {len(winners[arm])}'
    assert not list(data)
    paper=(root/'VectorGap.md').read_text()
    for name,title in zip(names,['Roughness','Normal'],strict=True):
        for arm,label in zip(arms,['Lower','Higher'],strict=True):
            v=rows[18023,0,arm,name]
            formatted=[f'{v[j]*1000000:.3f}' for j in (0,1,3,4)]
            assert '| '+' | '.join([title,label,*formatted])+' |' in paper.splitlines()
            assert all(rows[s,k,arm,name][j]>rows['-','-','coarse',name][0]+D('1e-9')
                       for s,k in grid for j in [0,1])
        assert f"{rows['-','-','coarse',name][0]*1000000:.3f}" in paper
    log=(root/'vector-gap.txt').read_text().splitlines()
    for line in ['rough opposite 3','normal opposite 9','rough error 23 0 41','rough midpoint 24 0 40',
                 'normal error 30 0 34','normal midpoint 31 0 33']:
        assert line in log
    assert 'in 23 and midpoint roughness error in 24' in paper
    assert '30 and 31, with nine disagreements' in paper


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
