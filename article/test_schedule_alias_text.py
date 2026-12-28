from pathlib import Path

base=Path(__file__).resolve().parent
def read(name):
    return (base/name).read_text().splitlines()

def check(suffix,rows):
    table=[l for l in read('ScheduleAlias'+suffix+'.md') if l.startswith('|')]
    expected=['| '+' | '.join(row)+' |' for row in rows]
    assert [l for l in table if l.split('|')[1].strip() in labels]==expected

data=[l.split() for l in read('schedule-alias.txt')]
fits=[r[0] for r in data[1:25] if r[1]=='smaller']
names=['Which sum is smaller or tied','Both sums','Four absolute differences','Four signed differences','Signed differences and coarse bytes','Storm pair identity']
labels=set(fits+names)
rows=[r[:1]+r[2:5]+[f'{float(z)*1e6:+.3f}' for z in r[6:8]] for r in data[1:25] if r[1]=='smaller']
for label,key in zip(names,'sign sums absolute signed bytes identity'.split()):
    rows.append([label,', '.join(r[0] for r in data[26:] if r[1]==key and r[10]!='bound') or 'none'])
check('',rows)
support=[l.split() for l in read('schedule-alias-support.txt')[1:]]
assert all(r[16]=='bound' for r in support)
s={(r[0],r[1]):r for r in support if r[2]=='any'}
check('Support',[[f,s[f,'bytes'][3]]+[s[f,k][6] for k in ['absolute','signed','bytes']] for f in fits])
e={(r[0],r[1]):r[4] for r in map(str.split,read('schedule-alias-exception.txt')[1:])}
check('Exception',[[f]+[e[f,k] if e[f,k]!='-' else 'impossible' for k in '01'] for f in fits])
