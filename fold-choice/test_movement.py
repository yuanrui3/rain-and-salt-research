"""Check lower bounds by decimal inequalities on original table columns."""
from decimal import Decimal as D
from pathlib import Path


def audit(root):
    def read(name):
        return [line.split() for line in (root/name).read_text().splitlines()]
    ice=read('midpoint.txt')
    material=read('vector-gap.txt')
    groups={}
    for line in ice[2:67]:
        row=dict(zip(ice[1],line,strict=True))
        for arm,j in [('main','0'),('both','1')]:
            sample='original' if row['seed']=='18023' else 'grid'
            groups.setdefault((arm,'ice',sample),[]).append((row['m'+j],row['mae'+j],ice[0][-1]))
    coarse={}
    for line in material[1:263]:
        row=dict(zip(material[0],line,strict=True))
        name=row['channel']
        if row['arm']=='coarse':
            coarse[name]=row['error']
        else:
            sample='original' if row['seed']=='18023' else 'grid'
            groups.setdefault((row['arm'],name,sample),[]).append(
                (row['midpoint'],row['error'],coarse[name]))
    assert len(groups)==12
    for arm,name,sample,r,g in read('movement.txt')[1:]:
        values=groups.pop((arm,name,sample))
        assert len(values)==(1 if sample=='original' else 64)
        slack=[]
        for m,e,c in values:
            u=D('1e-14')
            lo,hi=D(m)-u,D(e)+u
            scale=hi/1000
            margin=lo-D(c)-u
            assert lo>=D(r)*10*scale and margin>=D(g)/10**6 and margin>0
            slack.append((lo<(D(r)*10+1)*scale,margin<(D(g)+1)/10**6))
        assert all(map(any,zip(*slack)))
    assert not groups
    text=(root/'Movement.md').read_text()
    lookup={(a,n,s):(r,g) for a,n,s,r,g in read('movement.txt')[1:]}
    for a,label in [('main','Lower'),('both','Higher')]:
        for n,title in [('ice','Thickness'),('rough','Roughness'),('normal','Normal')]:
            r0,g0=lookup[a,n,'original']
            r,g=lookup[a,n,'grid']
            assert f'| {title} | {label} | {r0}% | {r}% | {g0} | {g} |' in text.splitlines()
    assert min(D(v[0]) for v in lookup.values())==D('91.2') and 'at least 91.2%' in text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
