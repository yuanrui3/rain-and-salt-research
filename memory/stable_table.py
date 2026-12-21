"""Build the public tables and check archived identities independently of the search."""
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def parse(summary,material):
    data = iter(line.split() for line in summary.splitlines())
    def take(*key):
        row = next(data)
        assert row[:len(key)]==list(key)
        return tuple(map(int,row[len(key):]))
    groups,largest,total = take('components')
    n,d,c,f,remaining = take('nights')
    cuts,levels,bits,ok = take('stable')
    assert total==2*n==1024 and 1<=groups<=total and 1<=largest<=total-groups+1
    assert groups*largest>=total and d+c==f and f+remaining==n and min(d,c,remaining)>=0
    assert 0<=cuts<=min(groups-1,remaining) and (cuts==0)==(remaining==0)
    assert levels==cuts+1 and bits==cuts.bit_length() and ok==int(f==0 and cuts<=31)
    assert take('within','2')==take('within','10')==(27,) and take('union')==(28,)
    controls = ['| Code | Histories changing | Nights with a change | Collisions at 2 s | Collisions at 10 s |',
                '|---|---:|---:|---:|---:|']
    for key,name in [('constant','Constant'),('uniform5','Uniform five bits'),('uniform8','Uniform eight bits'),
                     ('union','Earlier 28 cuts'),('stable','Minimum stable cuts for separable nights')]:
        values = take('control',key)
        h,m,a,b = values
        assert 0<=m<=n and m<=h<=2*m and 0<=min(a,b)<=max(a,b)<=n
        assert abs(a-b)<=m
        if key=='constant':
            assert values==(0,0,n,n)
        if key=='uniform5':
            coarse = values
        if key=='uniform8':
            assert a==b==121 and coarse[0]<=h and coarse[1]<=m and coarse[2]>=a and coarse[3]>=b
        if key=='union':
            assert a==b==0
        if key=='stable':
            assert values==(0,0,f,f)
        controls.append('| '+name+' | '+' | '.join(map(str,values))+' |')
    scores = ['| Step | Collision source | Nights | Frost | Roughness | Normal |','|---:|---|---:|---:|---:|---:|']
    surf = iter(material.splitlines())
    assert next(surf)=='step group roughness normal'
    for step in ('2','10'):
        flag,s,*values = next(data)
        assert flag=='floor' and s==step and len(values)==3
        cells = []
        for i,(key,label,num) in enumerate([('direct','Direct overlap',d),('chain','Chain only',c),
                                            ('forced','All forced',f)]):
            t,g,r,z = next(surf).split()
            assert t==step and key==g
            cell = [D(x) for x in (values[i],r,z)]
            assert all(x.is_finite() and x>=0 for x in cell)
            slack = D('1e-7') if num else D(0)
            assert all(x*n<=num*limit+slack for x,limit in zip(cell,[1,1,2],strict=True))
            cells.append(cell)
            scores.append(f'| {step} s | {label} | {num} | {values[i]} | {r} | {z} |')
        for j,(x,y,total) in enumerate(zip(*cells)):
            assert abs(x+y-total)<=D('1.5e-10' if j else '1.5e-12')
    assert next(data,None) is None and next(surf,None) is None
    return (groups,largest,d,c,f,remaining,cuts,levels,bits,ok),'\n'.join(controls),'\n'.join(scores)


if __name__=='__main__':
    print(*parse((HERE/'stable.txt').read_text(),(HERE/'stable_material.txt').read_text()),sep='\n\n')
