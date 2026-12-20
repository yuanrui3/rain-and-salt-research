"""Independent threshold and display audit using integer products."""
from fractions import Fraction as F
from pathlib import Path


def label(r,lo,hi,pct):
    a = r.numerator*(100-pct)
    b = r.denominator*(100+pct)
    if a*hi.denominator > b*hi.numerator:
        return 'excluded'
    if a <= b or a*lo.denominator < b*lo.numerator:
        return 'compatible'
    return 'unresolved'


def printed(r,limit,upper):
    x = r.numerator*limit.denominator
    y = r.denominator*limit.numerator
    whole,rem = divmod(max(0,x-y)*10**8,x+y)
    return F(whole+int(upper and rem>0),10**6)


def audit(source,report):
    ratios = {}
    for row in source[1:]:
        name,band,count,l,h,*angles = row.split()
        if band == '700':
            assert name not in ratios and count=='294'
            assert angles == ['45','0','70','60'] and F(l)==F(h)
            a,b = F(l).as_integer_ratio()
            assert 0<a<b
            ratios[name] = F(b+a,b-a)
    assert sorted(ratios) == ['S1','S2','S3']
    assert len(report)==18
    table = iter(report[6:])
    for gamma,line in zip((0,1,2,5),report[1:5],strict=True):
        tilt,low,high,_,_ = line.split()
        assert int(tilt)==gamma
        lo,hi = F(low),F(high)
        assert 1<=lo<=hi and (gamma or hi==1)
        for name in sorted(ratios):
            g,sample,bottom,top,*flags = next(table).split()
            assert g==tilt and sample==name
            r = ratios[name]
            assert F(bottom)==printed(r,hi,False) and F(top)==printed(r,lo,True)
            assert flags == [label(r,lo,hi,t) for t in (1,2,5)]


def check_article(text, report):
    rows = [line for line in text.splitlines() if line.startswith('| ') and '°' in line]
    assert len(rows)==4
    for i,angle in enumerate((0,1,2,5)):
        fields = [x.strip() for x in rows[i].strip('|').split('|')]
        assert fields[0] == f'{angle}°' and len(fields)==4
        for j,field in enumerate(fields[1:]):
            lo,hi = map(F,report[6+3*i+j].split()[2:4])
            a,b = int(lo*1000), -((-hi*1000)//1)
            bounds = (f'{a//1000}.{a%1000:03d}–{b//1000}.{b%1000:03d}%'
                      if b else '0%')
            assert field == bounds
    assert all(row.endswith('excluded unresolved compatible') for row in report[12:15])
    assert sum(line.split().count('unresolved') for line in report[6:]) == 4
    assert report[3].split()[3] == '1:0' and F(report[3].split()[1]) > F(1062599,10**6)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    here = Path(__file__).resolve().parent
    audit((here.parent/'cross-view'/'bounds.txt').read_text().splitlines(),
          (here/'results.txt').read_text().splitlines())
    check_article((here/'Results.md').read_text(),(here/'results.txt').read_text().splitlines())
    print('36 tilt decisions and 12 error intervals verified')
