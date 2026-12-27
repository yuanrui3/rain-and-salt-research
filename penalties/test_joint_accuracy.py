"""Synthetic key faults, overlap bounds and independently counted margins."""
from itertools import combinations, product
from pathlib import Path
from joint_accuracy import checked_join, limits, influence

HERE = Path(__file__).resolve().parent


def fixtures():
    for n in range(8):
        for x,y in product(range(n+1),repeat=2):
            hits = [len(set(range(x)).intersection(c)) for c in combinations(range(n),y)]
            assert set(hits)==set(range(limits(n,x,y)[0],limits(n,x,y)[1]+1))
    labels = list(product('LTH',repeat=4))
    keys = tuple(range(len(labels)))
    oracle = {k:''.join(v) for k,v in enumerate(labels)}
    columns = [list(zip(keys,v,strict=True)) for v in zip(*labels)]
    assert checked_join(keys,columns,oracle)==oracle
    rejected = 0
    for j in range(4):
        for mode in ('whole','values','keys','missing','duplicate'):
            copy = [col[:] for col in columns]
            col = copy[j]
            if mode=='whole':
                col.reverse()
            if mode=='values':
                col[0],col[-1] = (0,'H'),(80,'L')
            if mode=='keys':
                col[0],col[-1] = (80,'L'),(0,'H')
            if mode=='missing':
                col.pop()
            if mode=='duplicate':
                col[-1] = col[0]
            try:
                checked_join(keys,copy,oracle)
            except ValueError:
                rejected += 1
            else:
                raise AssertionError((j,mode))
    assert rejected==20


def verify(text,article,paper,old,physical):
    lines = text.splitlines()
    assert len(lines)==93
    data = {}
    for line in lines[1:82]:
        d,a,r,n,*v = line.split()
        assert len(v)==4 and all(x.isdigit() for x in v)
        data[d+a+r+n] = tuple(map(int,v))
    assert set(data)==set(map(''.join,product('LTH',repeat=4)))
    assert all(v[:2]==v[2:] for v in data.values())
    for i,(ref,mode) in enumerate(product(('10s','2s'),('byte','continuous'))):
        row, = [r.split() for r in physical.splitlines() if r.startswith(ref+' main ')]
        tally = [sum(v[i] for k,v in data.items() if k[:2]==d+a)
                 for d,a in product('LTH',repeat=2)]
        assert tally==list(map(int,row[2:11])) and sum(tally)==164
        for line in old.splitlines():
            if line.startswith('joint '+mode+' '):
                _,_,d,r,n,value = line.split()
                assert sum(v[i] for k,v in data.items() if k[0]+k[2:]==d+r+n)==int(value)
        for j,(a,group,size) in enumerate([('L','Lower',36),('H','Higher',31)]):
            count = data['L'+a+'HH'][i]
            cap = data['LLHH'][i]+data['LHHH'][i]
            name = 'Eight-bit' if mode=='byte' else 'Continuous'
            assert f'| {name} | {group} | {count} of {size} | 0–{cap} |' in article
            assert lines[82+2*i+j]==f'pattern {ref} {mode} {a} {count} of {size} total 164 range 0 {cap}'
    assert data['LLHH']==(9,12,9,12)
    assert lines[-3:]==['primary 9 also_continuous 4 changed_reference 0',
                        'changed_all byte 0','changed_all continuous 0']
    for phrase in ('Nine of 164','twelve pairs with continuous frost','Only four pairs',
                   'zero of 164 classifications','five occurred only','eight only with continuous frost'):
        assert article.count(phrase)==1
    for phrase in ('Nine of the 36 pairs','both shading drifts increase with eight-bit frost',
                   'Twelve of the 36','Four pairs showed it under both'):
        assert paper.count(phrase)==1


if __name__=='__main__':
    fixtures()
    verify((HERE/'joint_accuracy.txt').read_text(),(HERE/'JointAccuracy.md').read_text(),
           (HERE.parent/'PAPER.md').read_text(),(influence.HERE/'influence.txt').read_text(),
           (HERE/'storm_interval.txt').read_text())
    print('PASS 81 cells in four comparisons, earlier margins, 20 key and value faults')
