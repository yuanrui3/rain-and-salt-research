"""Check reported intervention, schedule and deletion claims."""
from pathlib import Path
from decimal import Decimal as D
assert __debug__
root=Path(__file__).resolve().parent
def records(name):
    return [line.split() for line in (root/(name+'.txt')).read_text().splitlines()]
def get(rows,*prefix):
    row,=[r[len(prefix):] for r in rows if r[:len(prefix)]==list(prefix)]
    return row
def table(path,lines):
    assert [r for r in path.splitlines() if r.startswith('|')][2:]==['| '+' | '.join(r)+' |' for r in lines]

a=records('commit')
b=records('commit-edges')
c=records('commit-deletion')
text,edges,delete=[(root/(k+'.md')).read_text() for k in ('Commit','CommitEdges','CommitDeletion')]
fields=('ice10','ice2','rough','normal')
pooled=[get(a,'pooled','56',key) for key in fields]
table(text,[[name]+[f'{D(pooled[k][i]):.6f}' for k in (0,2,3)] for i,name in
            enumerate(('None','Last only','First seven only','All eight'))])
assert all(r[13:16]==['0','0','128'] for r in a[1:])
assert [r[7:10] for r in pooled]==[['3','10','43'],['3','10','43'],['2','23','31'],['1','23','32']]
assert 10<D(pooled[0][3])/D(pooled[0][1])<D('10.5')
assert '43 pairs' in text and 'all 128 choices' in text
assert D(get(a,'64','32','ice10')[6])>0>D(get(a,'128','24','ice10')[6])

edge_table=[]
del_table=[]
for group,n,label in [('64',32,'32 at 64 minutes'),('128',24,'24 at 128 minutes'),('pooled',56,'All 56')]:
    low=[]
    for key in fields:
        cases=[get(b,group,str(step),key) for step in range(1,9)]
        assert all(row[1]=='0' and int(row[0])+int(row[2])==128 for row in cases)
        low.append(sum(int(row[0]) for row in cases))
        assert get(b,group,'nonempty',key)[:3]==(['5','0','250'] if group=='128' and key in ('rough','normal') else ['0','0','255'])
    assert low[:2]==[0,0]
    edge_table.append([label,'0',*map(str,low[2:])])
    assert get(b,group,'joint','masks','edges','minimum_future')==['0','0','-']
    for key in fields[:2]:
        assert get(c,group,key,'single')[:4]==['0','0',str(n*1024),'0']
        assert get(c,group,key,'break')==get(c,group,key,'negative')
    x,y=[get(c,group,key,'negative') for key in fields[:2]]
    assert x[0]==y[0]
    fmt=lambda v:f'{D(v)*1000:+.6f}'.replace('-','−')
    del_table.append([group+' minutes' if group!='pooled' else 'Pooled',f'{n*1024:,}',x[0],*map(fmt,x[3:5])])
table(edges,edge_table)
table(delete,del_table)
assert y[:3]==x[:3]==['12','7','1']
assert all(fmt(q) in delete for q in y[3:5])
assert 'Removing any 11' in delete
assert [i for i in range(1,9) if get(b,'pooled',str(i),'rough')[0]=='1']==[3,4]
