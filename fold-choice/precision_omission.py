"""Which conditional deletions reverse both comparisons across precisions?"""
from pathlib import Path
from test_feature_omit import audit


def flags(rows):
    masks=[0]*(64*164)
    channels=['byte_rough','byte_normal','continuous_rough','continuous_normal']
    for row in rows:
        seed,k,name,_,ids,ties=row.split()
        cell=(int(seed)-18024)*4+int(k)
        if name=='ice':
            continue
        for i in ids.split(','):
            if i!='-':
                masks[164*cell+int(i)]|=1<<channels.index(name)
    return masks


def tests():
    m=flags(['18024 0 byte_rough 1 0,1 2','18024 0 continuous_rough 1 0 1',
             '18024 0 continuous_normal 1 1 -','18024 0 byte_normal 1 - 2'])
    assert m[:3]==[5,9,0]
    assert (m[0] & (m[0]>>2))==1 and (m[1] & (m[1]>>2))==0


def main():
    tests()
    root=Path(__file__).parent
    audit(root)
    log=(root/'feature-omit.txt').read_text().splitlines()
    rows=log[1:next(i for i,row in enumerate(log) if row.startswith('metric '))]
    m=flags(rows)
    events=[set(),set()]
    for row in rows:
        s,k,name,_,ids,_=row.split()
        if name!='ice' and ids!='-':
            field,channel=name.split('_')
            events[field=='continuous'].update(((s,k),int(j),channel) for j in ids.split(','))
    print('unit neither byte_only continuous_only both union overlap_ratio')
    for j,(unit,n,project) in enumerate([
        ('combination',64,lambda x:x[0]),('deletion',10496,lambda x:x[:2]),
        ('index',164,lambda x:x[1])]):
        b,c=[set(map(project,side)) for side in events]
        table=[n-len(b|c),len(b-c),len(c-b),len(b&c)]
        counts=[0]*4
        for i in range(n):
            group=m[164*i:164*i+164] if j==0 else ([m[i]] if j==1 else m[i::164])
            counts[int(any(x&3 for x in group))+2*int(any(x&12 for x in group))]+=1
        assert counts==table
        assert len(b)==[20,168,67][j] and len(c)==[29,147,43][j]
        print(unit,*table,len(b|c),f'{len(b&c)/len(b|c):.6f}')
        if j==1:
            both=len(b&c)
    common=len({x[:2] for x in events[0]&events[1]})
    assert common==sum(bool(x&(x>>2)) for x in m)
    print('shared_channel',common,'disjoint_channels',both-common)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
