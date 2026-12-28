"""Independent checks for the pond brief. No new weather or refits."""
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
import xml.etree.ElementTree as ET
import csv
from pond_brief import parse,plot,report,direction,D,HERE,PLAN,sha256

assert __debug__
assert sha256((HERE/'PondBriefPlan.md').read_bytes()).hexdigest()==PLAN
root=HERE.parent
paper=(HERE/'PondBrief.md').read_text()
lines=(root/'fold-choice/feature-draw.txt').read_text().splitlines()
g=parse(lines)
assert parse([lines[0],*reversed(lines[1:65]),*lines[65:]])==g
for k,bogus in [(0,lines[0].replace('ice','rough')),(1,lines[2]),(1,lines[1].replace('18024','18040')),
                (1,lines[1].replace('18024 0','18024 4')),(1,lines[1]+' 0')]:
    altered=lines.copy()
    altered[k]=bogus
    try:
        parse(altered)
    except (ValueError,AssertionError):
        pass
    else:
        raise AssertionError('bad row accepted')
assert [direction(D(x)) for x in ('-2e-9','-1e-9','0','1e-9','2e-9')]==[-1,0,0,0,1]

xml=(HERE/'pond-brief.svg').read_text()
assert xml==plot(g)+'\n'
doc=ET.fromstring(xml)
marks={m.attrib['id']:m for m in doc.findall('{*}g') if 'id' in m.attrib}
assert len(marks)==256
flags={}
signs=[]
headers=['ice','contrast_error','byte_rough','byte_normal']
for r in csv.DictReader(lines[:65],delimiter=' '):
    seed,j=int(r['seed']),int(r['partition'])
    sign=[]
    for k,column in enumerate(headers):
        v=float(r[column])
        d=-1 if v< -1e-9 else 1 if v>1e-9 else 0
        sign.append(d)
        mark=marks[f'm{k}-{seed}-{j}']
        x=70+(k%2)*520+29*(seed-18024)
        y=160+(k//2)*185+j*25
        assert mark.attrib['transform']==f'translate({x} {y})'
        assert mark[0].attrib['fill']=={-1:'#086d70',0:'#59616b',1:'#b74920'}[d]
        assert mark[1].attrib['d']=={-1:'M-6 -3 L0 4 L6 -3',1:'M-6 3 L0 -4 L6 3',0:'M-6 0 H6'}[d]
    signs.append(sign)
    flags[seed,j]=sign[0]==-1 and sign[2:]==[1,1]
    assert min(float(r[key]) for key in ('main_error','both_error'))>0.000320352
rows=[sum(flags[i,j] for j in range(4)) for i in range(18024,18040)]
cols=[sum(flags[i,j] for i in range(18024,18040)) for j in range(4)]
assert cols==[6,8,9,9]
hist=[rows.count(i) for i in range(5)]
assert hist==[0,5,7,3,1]
with redirect_stdout(StringIO()) as text:
    report(g)
assert text.getvalue()==(HERE/'pond-brief.txt').read_text()
summary=text.getvalue().splitlines()
for line,values in zip(summary[:4],zip(*signs),strict=True):
    assert list(map(int,line.split()[-3:]))==[values.count(i) for i in (-1,0,1)]
assert summary[4]=='partitions 6 8 9 9' and summary[5]=='histogram 0 5 7 3 1'
assert summary[6]=='mixed 15' and '15 of 16 draws' in paper
for key,n,totals in [('partition',4,rows),('draw',16,cols)]:
    count=sum(k*(n-k) for k in totals)
    denominator=len(totals)*n*(n-1)//2
    assert f'change {key} {count} {denominator}' in summary
    assert f'{count} of {denominator}' in paper
assert [sum(v[k]>0 for v in signs) for k in range(4)]==[0,4,35,33]
assert all(s in paper for s in ('60 of 64 comparisons','rose in 35','rose in 33','original joint success criterion failed'))
def archive(name):
    return [r.split() for r in (root/'penalties'/name).read_text().splitlines()]
weather=archive('weather.txt')
def extract(*keys):
    row,=[r for r in weather if tuple(r[:len(keys)])==keys]
    return list(map(D,row[len(keys):]))
for arm,label in [('main','Lower weight'),('both','Higher weight'),('scaled','Scaled control'),('coarse','Uncorrected solver')]:
    ice,rough,normal=[extract('modes',arm,key)[-1] for key in ('ice','rough','normal')]
    error=extract('errors',arm,'average')[3]
    assert f'| {label} | {ice*1000:.3f} | {error*1000:.3f} | {rough*10**6:.2f} | {normal*10**6:.2f} |' in paper
assert f"{extract('errors','coarse','average')[5]:.8f}" in paper
assert extract('counts','coarse')[-2]==0
assert weather[-1]=='interaction rule fail coarse rule fail'.split()
joint=[r for r in archive('joint_accuracy.txt') if len(r)==8 and all(x in ('L','T','H') for x in r[:4])]
assert len(joint)==81
assert sum(int(r[4]) for r in joint)==164
assert sum(int(r[4]) for r in joint if r[0]=='L' and r[2:4]==['H','H'])==12
assert 'Only 12 of the 164 pairs' in paper
stages={r[2]:[float(x) for x in r[3:5]] for r in archive('stages.txt') if r[:2]==['rms','all']}
assert stages['rime'][1]>stages['rime'][0]
for name in ('rough','normal'):
    a,b=stages['continuous_'+name]
    c,d=stages['byte_'+name]
    assert d/c>b/a>1
