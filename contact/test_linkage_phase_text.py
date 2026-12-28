"""Connect the tables, plot coordinates and summary claims to the verified records."""
from pathlib import Path
from xml.etree import ElementTree as ET
from linkage_phase_figure import figure

root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text()
lines=[l.split() for l in read('linkage-phase.txt').splitlines()[1:]]
data=[row for row in lines if row[0]!='summary' and row[1] in ('3','7')]
def number(z):
    return f'{float(z)*1e6:+.3f}'.replace('-','−')
text=read('LinkagePhase.md')
assert [line for line in text.splitlines() if line.startswith('| ')][2:]==[
    '| '+' | '.join(row[:2]+[number(row[i]) for i in [2,3,5,7]])+' |' for row in data]
assert [r[3] for r in lines if r[0]=='summary']==['44','44','43','42']
assert '44, 44, 43 and 42' in text
assert all((r[4]=='reverse')==(r[0]=='100') for r in data)
assert len(data)==8 and sum(r[6]=='reverse' for r in data)==5 and all(r[8]=='no' for r in data)
assert read('linkage-phase.svg')==figure()+'\n'
svg=ET.fromstring(figure())
points=[e for e in svg if e.tag.endswith('circle') or e.get('width')=='10' or e.get('d','').endswith('Z')][3:]
assert len(points)==24
for panel,time in enumerate(('3','7')):
    for i,row in enumerate(r for r in data if r[1]==time):
        a,b,c=points[panel*12+3*i:panel*12+3*i+3]
        x=[float(a.get('cx')),float(b.get('x'))+5,float(c.get('d').split()[0][1:])]
        y=[int(a.get('cy')),int(b.get('y'))+5,int(c.get('d').split()[1])+7]
        for j,index in enumerate((2,7,5)):
            assert abs(x[j]-(388+500*panel+2e6*float(row[index])))<.000051
            assert y[j]==204+66*i+14*j
joint=read('LinkagePhaseJoint.md')
a,b=[s.split() for s in read('linkage-phase-joint.txt').splitlines()[1:]]
assert all(number(z) in joint for z in (a[7],a[8],b[4]))
paper=(root.parent/'article/ShortPaper.md').read_text()
assert 'five of eight' in paper and '116 of 221' in paper
assert '](linkage-phase.svg)' in text
