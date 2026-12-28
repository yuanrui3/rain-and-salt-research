"""Keep all three summary tables aligned with the verified reports."""
from pathlib import Path

HERE=Path(__file__).resolve().parent
def rows(filename):
    return [r.split() for r in (HERE/('coupled-audit-'+filename+'.txt')).read_text().splitlines()]

def table(name):
    lines=(HERE/('CoupledAudit'+name+'.md')).read_text().splitlines()
    return [[item.strip() for item in line[1:-1].split('|')] for line in lines if line.startswith('|')][2:]

def shown(value,width=8):
    return f'{float(value):+.{width}f}'.replace('-','−')

assert __debug__
switch={tuple(r[:3]):r[3:] for r in rows('switch')}
quota={tuple(r[:2]):r[2:] for r in rows('quota') if r[0] in ('reference','neural')}
joint=rows('joint')[1:]
names={'reference':'Analytic','neural':'Neural','scalar':'Intensity'}
expected=[]
for split,group in [('test','Ordinary'),('longer','Longer')]:
    for key in ('scalar','reference','neural'):
        label=names[key]+(' roughness' if key!='scalar' else '')
        a,b=[shown(switch[split,key,t][0],6) for t in ('2s','10s')]
        limits=' to '.join(shown(x,6) for x in switch[split,key,'mixed'])
        expected.append([group,label,a,b,limits])
assert table('Switch')==expected
expected=[]
for key in ('reference','neural'):
    row=[names[key]]
    for tag in ('2s','10s','upper','witness'):
        k,v=quota[key,tag][:2]
        row.append(('' if k=='0' else k+' switches, ')+shown(v))
    expected.append(row)
assert table('Quota')==expected
assert table('Joint')==[[names[m]+' comparison',k,shown(a),shown(b)] for m,k,a,b in joint]
assert [switch['test',k,'some'][0] for k in ('reference','neural')]==['22','23']
assert all(row[0]=='none' for (s,m,t),row in switch.items()
           if t in ('fixed','every') or (t=='some' and (s=='longer' or m=='scalar')))
assert '24 of the 128 ordinary nights suffice' in (HERE/'CoupledAuditJoint.md').read_text()
