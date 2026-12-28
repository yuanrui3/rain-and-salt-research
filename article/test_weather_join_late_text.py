from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text()
def rows(name):
    return [s.split() for s in read('weather-join-'+name+'.txt').splitlines()[1:]]
late=read('WeatherJoinLate.md')
final=read('WeatherJoinPrice.md')
data={(r[0],r[1],r[2]):r for r in rows('late')}
floor={(r[1],r[2]):r[-1] for r in rows('floor') if r[0]=='summary'}
for a,b,d,status,attempts,name,price,*tail in rows('price'):
    assert status=='excluded' and 'p = '+price in final
    pattern=floor[a,b]
    assert pattern.index('?')==int(d)-2
    floor[a,b]=pattern.replace('?','E')
for a,label in [('residual','Residual'),('raw','Raw')]:
    for b,field in [('rough','Roughness'),('normal','Normal')]:
        anyrow=data[a,b,'all']
        checked=data[a,b,'combined']
        assert int(anyrow[10])==19680 and checked[10:12]==['9000','0']
        signs=['Yes' if float(row[5])<0 else 'No' for row in (anyrow,checked)]
        assert '| '+' | '.join([label,field,f'{int(anyrow[11]):,}',*signs])+' |' in late
        code=floor[a,b]
        if code=='impossible':
            first='Already impossible without the check'
        else:
            assert code=='P'*code.count('P')+'E'*code.count('E') and len(code)==10
            first=str(code.index('E')+2)
        assert f'| {label} | {field} | {first} |' in final
