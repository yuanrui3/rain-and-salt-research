"""Audit the three summaries against the exact rows."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(suffix):
    return [line.split() for line in (ROOT/('contact-bias'+suffix+'.txt')).read_text().splitlines()[1:]]


def doc(suffix):
    return (ROOT/('ContactBias'+suffix+'.md')).read_text()


data = rows('')
for group,name in [('channel','Persistent per channel'),('reset','Reset at eviction'),
                   ('frame','Shared within each second'),('free','Free per reading')]:
    values = []
    for task in ('case','loss','shift'):
        success = [int(r[2]) for r in data if r[0]==task and r[1]==group and r[3]=='0' and r[5]=='0']
        values.append(str(max(success,default=None)))
    assert '| '+name+' | '+' | '.join(values)+' |' in doc('')
    assert all(r[8]=='6,9' if r[0]=='shift' else r[5]!='0' for r in data if r[3]=='6')

peaks = {(n,q,g,int(r)):(int(l),int(h),s) for n,q,g,r,l,h,s in rows('-bounds')}
assert peaks['ordinary','given','channel',2]==(0,8,'within')
assert peaks['ordinary','shared','channel',2]==(0,16,'ambiguous')
assert peaks['half','shared','reset',0][0]==20
assert peaks['offset','shared','reset',0][0]==0
for r,counts in [(0,[5,6,0]),(2,[5,0,6]),(4,[3,0,8])]:
    statuses = [s for (n,q,g,k),(l,h,s) in peaks.items() if (q,g,k)==('shared','channel',r)]
    assert [statuses.count(s) for s in ('above','within','ambiguous')]==counts
assert 'another history with a discrepancy of 16 µm' in doc('Bounds')

answers = {(n,q,g,w,int(r)):s for n,q,g,w,r,num,s in rows('-loss')}
assert answers['ordinary','given','channel','sparse',0]=='5,6,7,8,censored'
assert answers['ordinary','given','channel','all',2]=='8'
assert answers['ordinary','shared','channel','all',2]=='8,9,censored'
assert all(',' in s for (n,q,g,w,r),s in answers.items() if w=='sparse')
for r in range(11):
    for g in ('channel','reset'):
        unique = {n:s for (n,q,a,w,k),s in answers.items()
                  if (q,a,w,k)==('shared',g,'all',r) and ',' not in s}
        if g=='reset' or r>=2:
            assert unique=={'late-return':'censored'}
        if g=='channel':
            label = str(r) if r<2 else '2 through 10'
            assert f'| {label} µm | {len(unique)} | {11-len(unique)} |' in doc('Loss')
