"""Constructed histories for the contact evidence rules in Witness.md."""
from itertools import product
from witness import assess, loss

CASES = {'ordinary':12,'early':12,'delayed':12,'offset':12,'reverse':12,'half':12,
         'none':12,'return':12,'late-return':12,'short':10,'minimum':11,
         'partial':5,'release-only':4,'threshold':12,'delta-limit':12}


def packet(case='ordinary'):
    histories = []
    for command,policy in product(('hit','miss'),('ample','limited')):
        capacity = 1 if policy=='limited' else 2
        rows = []
        records = []
        for t in range(CASES[case]+1):
            touch = command=='hit' and t in (2,3)
            if t==2 and touch:
                records.append('contact')
            if t==6:
                records.append('dummy')
            reason = 'none'
            if len(records)>capacity:
                assert records.pop(0)=='contact'
                reason = 'capacity'
            effect = 80 if 2<=t<=8 else 0
            if case=='none':
                effect = 0
            if case in ('return','late-return'):
                effect = 80 if 2<=t<=4 or t==(9 if case=='return' else 11) else 0
            if case=='threshold':
                effect = {2:11,3:-11,4:10,5:-10}.get(t,0)
            level = 1000 + (effect if command=='hit' else 0)
            if t>=6 and policy=='limited':
                if case=='offset':
                    level += 40
                if command=='hit':
                    if case=='early':
                        level = 1000
                    elif case=='delayed' and t<=10:
                        level = 1080
                    elif case=='reverse':
                        level -= 2*effect
                    elif case=='half':
                        level -= effect//2
                    elif case=='delta-limit':
                        level += 10
            rows.append(dict(time=t,level=level,contact=touch,pressure=2 if touch else 0,
                             gap=-10 if touch else 101,trace='contact' in records,
                             occupancy=len(records),reason=reason,
                             identity=dict(build='v1',object='wheel',event='pass1',site='point1',
                                           surface='ground',unit='um',forcing='fixed',other_actions='none')))
        histories.append(dict(command=command,policy=policy,capacity=capacity,rows=rows))
    return histories


def reverse(values):
    end = len(values)-1
    for t in range(end,-1,-1):
        if not -10<=values[t]<=10:
            return ('censored',end) if t>end-3 else ('bracket',t,t+1,end-t-1)
    return ('never',)


def scan():
    total = 0
    for end in range(4,13):
        for bits in product((False,True),repeat=end-1):
            values = [0,0]+[(-1)**j*(10+bit) for j,bit in enumerate(bits)]
            assert loss(values)==reverse(values)
            total += 1
    assert total == 4088
    print('PASS reverse scan',total)


def valid():
    expected = {'none':('never',),'return':('bracket',9,10,2),'late-return':('censored',12),
                'partial':('censored',5),'release-only':('censored',4),'short':('censored',10),
                'minimum':('bracket',8,9,2),'threshold':('bracket',3,4,8)}
    differences = {'early':(-80,0,-80,'lost',True),'delayed':(80,0,80,'stale',True),
                   'offset':(40,40,0,'same-status',False),'reverse':(-160,0,-160,'reversed',False),
                   'half':(-40,0,-40,'same-status',True),'delta-limit':(10,0,10,'same-status',False)}
    print('case end storage effect hit_errors miss_errors contrast_errors')
    print('sample case time hit_um miss_um contrast_um status magnitude_changed')
    for case,end in CASES.items():
        histories = packet(case)
        result = assess(histories)
        assert result==assess(histories[::-1])
        assert result['release']==(3,4) and result['end']==end
        assert result['storage']==('incomplete' if end in (4,5) else 'observed')
        assert result['effect']==expected.get(case,('bracket',8,9,3))
        rows = result['errors']
        assert [r[0] for r in rows]==list(range(6,end+1))
        counts = [sum(row[j]!=0 for row in rows) for j in (1,2,3)]
        print('case',case,end,result['storage'],'/'.join(map(str,result['effect'])),*counts)
        for t,*observed in rows:
            active = {'delayed':(9,10),'offset':range(6,13),'delta-limit':range(6,13)}.get(case,(6,7,8))
            wanted = (0,0,0,'same-status',False)
            if t in active and case in differences:
                wanted = differences[case]
            assert tuple(observed)==wanted
            print('sample',case,t,*observed)
    for gap in (-10,10):
        data = packet()
        for j in (0,1):
            data[j]['rows'][2].update(gap=gap,pressure=1.0001)
        assess(data)


def invalid():
    checks = [
        ('collision',0,2,'contact',False), ('collision',2,2,'contact',True),
        ('hit evidence',0,2,'pressure',1), ('hit evidence',1,3,'gap',11),
        ('hit evidence',1,3,'gap',-11), ('clearance evidence',2,4,'gap',100),
        ('clearance evidence',0,4,'pressure',.01), ('witness mismatch',1,3,'pressure',3),
        ('clock',2,5,'time',4), ('clock',1,4,'time',5), ('integer field',0,5,'time',True),
        ('integer field',1,7,'level',float('nan')), ('pressure',1,7,'pressure',float('inf')),
        ('flag',0,6,'trace',1), ('retention',0,9,'trace',False), ('retention',2,3,'trace',True),
        ('occupancy',1,6,'occupancy',2), ('eviction reason',1,6,'reason','none'),
        ('eviction reason',0,6,'reason','capacity'), ('unit',3,1,'unit','mm'),
        ('initial field',0,0,'level',1001), ('pre-eviction difference',1,5,'level',1081),
        ('fields',1,6,'level',None), ('capacity',0,-1,'capacity',1),
        ('branch identity',1,-1,'policy','ample'), ('unmatched window',2,-1,'rows','shorten')]
    checks += [('unmatched identity',1,5,k,'other') for k in
               ('surface','site','object','event','build','forcing','other_actions')]
    for why,j,t,key,value in checks:
        data = packet()
        item = data[j] if t<0 else data[j]['rows'][t]
        if key=='rows':
            item[key].pop()
        elif value is None:
            del item[key]
        elif key in item:
            item[key] = value
        else:
            item['identity'][key] = value
        try:
            assess(data)
        except ValueError as exc:
            assert str(exc)==why,(key,why,str(exc))
        else:
            raise AssertionError((key,why))
        print('reject',j,t,key,why)
    data = packet()
    for j in (0,1):
        data[j]['rows'][1]['level'] += 1
    try:
        assess(data)
    except ValueError as exc:
        assert str(exc)=='baseline'
    else:
        raise AssertionError('baseline')
    print('reject both hits at 1 baseline')
    print('PASS',len(CASES),'valid and',len(checks)+1,'rejected')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    scan()
    valid()
    invalid()
