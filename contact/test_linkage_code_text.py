from pathlib import Path
from test_linkage_code import masks,raw,np
root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text()
def rows(name):
    return [s.split() for s in read(name+'.txt').splitlines()[1:]]
def check(name,expected):
    table=[l for l in read(name+'.md').splitlines() if l.startswith('| ')]
    assert table[2:]==['| '+' | '.join(row)+' |' for row in expected]

exact=masks('neural','exact')
assert np.array_equal(exact.sum(axis=1)>1,raw[2][0][0]==0)
values={(a,b):r for a,b,*r in rows('linkage-code')}
data=[]
for key,label in [(('none','0'),'None'),(('neural','6'),'Neural, 6 bits per component'),
                  (('neural','8'),'Neural, 8 bits per component'),(('neural','exact'),'Neural, exact')]:
    links,sites,moved,rejected,gap,*_=values[key]
    data.append([label,links,moved,f'{float(gap)*1e6:+.3f}'.replace('-','−')])
check('LinkageCode',data)
p={(r,m):n for r,m,links,n,*_ in rows('linkage-parity')}
check('LinkageParity',[[label]+[p[r,m] for m in ['none','sum','pair','xy8']]
       for r,label in zip(['1','2','4'],['Axial step','Also diagonal step','Also two axial steps'])])
t={(r,s):q for r,s,a,b,q,*_ in rows('linkage-tolerance')}
check('LinkageTolerance',[[label]+[t[r,s] for s in ['3','7','8']]
        for r,label in zip(['1','2','4','400'],['1 cm','√2 cm','2 cm','Unlimited on this grid'])])
joint=[(row[2],row[3]) for row in rows('linkage-joint-code') if row[7]=='win']
assert joint==[('5','6'),('3','32'),('3','saved7'),('2','saved7')]
text=read('LinkageJointCode.md')
assert all(s in text for s in ['five code levels','6% on three seconds','32% on three seconds'])
