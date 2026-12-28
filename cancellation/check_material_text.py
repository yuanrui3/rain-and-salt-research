"""Check all sign summaries and displayed rows in the shared-choice note."""
from pathlib import Path
from decimal import Decimal as D
from itertools import product

HERE=Path(__file__).resolve().parent
def verify(text,report):
    records={}
    for line in report.splitlines()[1:-1]:
        step,forecast,channel,material,*v=line.split()
        key=step,forecast,channel,material
        assert key not in records
        assert v[7:]==['0000','0110']
        a,b,c,d,mid,lo,hi=map(D,v[:7])
        assert lo==a and lo<min(b,c,d)<=max(b,c,d)<hi
        records[key]=(a,b,c,d,mid,lo,hi)
    assert set(records)==set(product(['2','10'],['WeatherFlag','Combined'],['normal','roughness'],['table','neural']))
    rows=[]
    for step,forecast,model in product(['2','10'],['WeatherFlag','Combined'],['table','neural']):
        a,b,c,d,mid,lo,hi=records[step,forecast,'normal',model]
        assert a*b>0 and a*c>0 and d>0 and mid<0
        assert records[step,forecast,'roughness',model][5]>0
        numbers=[format(q,'+.3f').replace('-','−') for q in (a,b,c,d)]
        rows.append('| '+' | '.join([step+' s',forecast,model.title(),*numbers])+' |')
    assert rows==[line for line in text.splitlines() if line.startswith(('| 2 s |','| 10 s |'))]
    assert sum(v[0]<0 for k,v in records.items() if k[2]=='normal')==6
    assert 'six of eight normal scores' in text and 'None improved with four independent choices.' in text
    assert '0000/1111 minimized error, and 0110/1001 maximized it' in text
    a,*_,hi=records['2','WeatherFlag','normal','neural']
    assert f'{a:+.3f} to {hi:+.3f}'.replace('-','−') in text

if __name__=='__main__':
    t=(HERE/'MaterialChoice.md').read_text()
    r=(HERE/'material-choice.txt').read_text()
    verify(t,r)
    for text,report in [(t.replace('−0.253','+0.253'),r),(t.replace('six of eight','all eight'),r),
                        (t,r.replace('0110','0101',1)),(t,r.replace('0.424760725','-0.424760725')),
                        (t,r.replace('2 Combined','2 WeatherFlag',1))]:
        try:verify(text,report)
        except AssertionError:continue
        raise AssertionError('alteration missed')
    print('PASS both channels, eight displayed rows, all extrema, five negative controls')
