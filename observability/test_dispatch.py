"""Independent unit-step audit of invented command and contact packets."""
from itertools import combinations
from dispatch import combined,check_spans,execution,join
from dispatch_fixture import spans,fixture
from test_contact_join import fixture as packet


def accepts(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return False
    return True


def expand(records,ends):
    expected = [next(i for i,t in enumerate(ends) if t>u) for u in range(12)]
    ticks,values,events = [],[],[]
    for r in records:
        for key in ('start','stop','call'):
            assert type(r[key]) is int
        assert r['start']<r['stop']
        for tick in range(r['start'],r['stop']):
            assert r['call']==expected[tick]
            ticks.append(tick)
            values.append(r['pressed'])
        events.extend((r['start'],x) for x in r['tokens'])
    assert ticks==list(range(12))
    return values,events


def enumeration():
    target = [False,False,True,True]+[False]*8
    commands = [(2,'press'),(4,'lift')]
    for index,ends in enumerate(([12],[6,12])):
        counts = [0]*7
        for start,end in combinations(range(12),2):
            records = spans(ends,(start,end))
            states,events = expand(records,ends)
            expected = [start<=t<end for t in range(12)]
            assert states==expected and events==[(start,'press'),(end,'lift')]
            runs = fixture()
            next(x for x in runs if x['run']==f'run-{index}-0-1')['spans']=records
            accepted = accepts(execution,runs)
            sparse = not states[0] and not states[6] and not states[-1]
            same = sum(states)==2 and not states[-1]
            actual = [True,same,same and sparse,events==commands,states==target,accepted,accepted!=(states==target)]
            counts = [n+int(v) for n,v in zip(counts,actual)]
            assert accepted==(events==commands)==(states==target)
        print('schedule',index,*counts)
    ends = [2,4,12]
    control = spans(ends,(2,4))
    assert expand(control,ends)==(target,commands)
    check_spans(ends,commands,control)
    assert not accepts(check_spans,ends,commands,control+[dict(start=12,stop=13,call=3,tokens=['press'],pressed=True)])
    control[1]['call']=0
    assert not accepts(check_spans,ends,commands,control)


def mutations():
    names = ('base','dense','reverse','zero','duplicate','missing','call','clock','absent',
             'moved','deferred','repeated','stale','unlogged','miss','pressure')
    for name in names:
        plan,views,physical = packet()
        runs = fixture(name=='dense')
        hit = next(r for r in runs if r['run']=='run-1-0-1')
        miss = next(r for r in runs if r['run']=='run-1-1-1')
        rows = hit['spans']
        if name=='reverse':
            runs.reverse()
        elif name=='zero':
            rows[1]['stop']=2
        elif name=='duplicate':
            miss['run']=hit['run']
        elif name=='missing':
            runs = [r for r in runs if r['run'].startswith('run-0-')]
        elif name=='call':
            rows[-1]['call']=0
        elif name=='clock':
            rows[0]['stop']=2.
        elif name=='absent':
            hit['spans']=spans([6,12])
        elif name=='moved':
            hit['spans']=spans([6,12],(3,4))
        elif name=='deferred':
            hit['spans']=spans([6,12])
            hit['spans'][1]['tokens']=['press','lift']
        elif name=='repeated':
            rows[1]['tokens'].append('press')
        elif name=='stale':
            rows[2]['pressed']=True
        elif name=='unlogged':
            rows[2]['tokens']=[]
        elif name=='miss':
            miss['spans']=spans([6,12],(2,4))
        elif name=='pressure':
            target = next(r for r in physical if r['run']=='run-1-0-1')
            target['branch']['rows'][2]['pressure']=0
        flags = [accepts(join,plan,views,physical),accepts(execution,runs),accepts(combined,plan,views,physical,runs)]
        ok = name in names[:3]
        assert flags==[name!='pressure',ok or name=='pressure',ok]
        print(name,*map(int,flags))
    level,visible = combined(*packet(True),fixture())
    assert len(level)==8 and not any(visible.values())


if __name__=='__main__':
    enumeration()
    mutations()
