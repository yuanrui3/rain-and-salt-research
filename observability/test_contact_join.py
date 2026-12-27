"""Controlled joins with no renderer, measured data or solver calls."""
from copy import deepcopy
from itertools import permutations
from math import factorial,prod
from collections import Counter
from contact_join import join,check_labels,assess
from test_matched_views import example
from test_storage_control import suffix
from storage_control import validate_storage
from test_witness import packet


def fixture(hidden=False):
    plan,a,b=example(film=(0,)*4,visible=(0,1,1,1) if hidden else (1,)*4)
    plan.update(end_s=12,updates=[[12],[6,12]])
    for h,hist in enumerate(plan['histories']):
        hist.update(weather=[(12,'fixed')],actions=[] if h else [(2,'press'),(4,'lift')])
    writes=[[[2,'contact'],[6,'dummy']],[[6,'dummy']]]
    plan['storage']=dict(capacities=[1,2],writes=writes,trace='contact')
    streams=[]
    for s,case in enumerate(('ordinary','offset')):
        for record in packet(case):
            h=int(record['command']=='miss')
            c=record['capacity']
            for row in record['rows']:
                row['identity'].update(site='a',surface='ice',build=plan['locked']['build'])
            streams.append(dict(schedule=s,updates=list(plan['updates'][s]),reset='same-start',
                                run=f'run-{s}-{h}-{c}',state=format(100+4*s+2*h+c,'064x'),branch=record))
    packets=[]
    for c in (1,2):
        left,right=deepcopy((a,b))
        for run in left+right:
            s,h=run['schedule'],run['branch']
            hist=plan['histories'][h]
            frame=run['frame']
            frame.update(time_s=12,state=format(100+4*s+2*h+c,'064x'))
            frame['anchors'][0]['level_um']=1040 if s and c==1 else 1000
            run.update(weather=deepcopy(hist['weather']),actions=deepcopy(hist['actions']),
                       updates=list(plan['updates'][s]),storage=suffix(c,writes[h]),
                       run=f'run-{s}-{h}-{c}')
        packets.append(dict(capacity=c,first=left,second=right))
    return plan,packets,streams


def labels():
    plan,packets,streams=fixture()
    # Only the outer stream labels vary. Neither original reader sees them.
    assert validate_storage(plan,packets)['status']=='checked'
    for s in (0,1):
        assert assess([r['branch'] for r in streams if r['schedule']==s])['end']==12
    levels,visible=join(plan,packets,streams)
    roles=[{(v['schedule'],v['branch'],p['capacity']):v['run']
            for p in packets for v in p[role]} for role in ('first','second')]
    assert all(visible.values()) and len(levels)==8
    for (s,h,c),x in levels.items():
        assert x==levels[s,1-h,c]==1000+40*s*(2-c)
    other,visible=join(*fixture(True))
    assert other==levels and not any(visible.values())
    for r in packets:
        r['first'].reverse()
    assert join(plan,packets[::-1],streams[::-1])[0]==levels
    names={key:'run-%d-%d-%d'%key for key in levels}
    by_label={name:levels[key] for key,name in names.items()}
    total=same=accepted=0
    for assignment in permutations(names.values()):
        total+=1
        mapped=dict(zip(names,assignment,strict=True))
        same+=all(levels[key]==by_label[label] for key,label in mapped.items())
        try:
            check_labels(mapped,roles)
        except ValueError:
            continue
        accepted+=1
        assert mapped==names
    assert total==factorial(8) and accepted==1
    # Cross-check all 28 simple transpositions through the entire pipeline.
    for i in range(8):
        for j in range(i):
            altered=deepcopy(streams)
            altered[i]['run'],altered[j]['run']=altered[j]['run'],altered[i]['run']
            try:
                join(plan,packets,altered)
            except ValueError as exc:
                assert str(exc)=='run assignment'
                continue
            raise AssertionError('accepted swapped IDs')
    assert same==prod(factorial(n) for n in Counter(levels.values()).values())
    print('separate level_only joined',total,same,accepted)


def faults():
    for fault in ('state','level','absent','duplicate','run','time','site','contact','capacity','shift','swap'):
        p,v,r=fixture()
        if fault=='state': r[0]['state']='e'*64
        if fault=='level': v[0]['first'][0]['frame']['anchors'][0]['level_um']=0
        if fault=='absent': del v[1]['second'][0]['frame']['anchors'][0]['level_um']
        if fault=='duplicate': r[0]['run']=r[1]['run']
        if fault=='run': del r[0]['run']
        if fault=='time': v[0]['first'][0]['frame']['time_s']=11
        if fault=='site':
            for stream in r:
                for row in stream['branch']['rows']:
                    row['identity']['site']='b'
        if fault=='contact': r[0]['branch']['rows'][2]['pressure']=0
        if fault=='capacity': v.pop()
        if fault=='shift':
            for seq in p['storage']['writes']: seq[-1][0]=7
            for q in v:
                for z in q['first']+q['second']: z['storage']['events'][-1][0]=7
        if fault=='swap':
            a,b=p['histories']
            a['actions'],b['actions']=b['actions'],a['actions']
            for q in v:
                for z in q['first']+q['second']: z['actions']=deepcopy(p['histories'][z['branch']]['actions'])
        try:
            for s in (0,1):
                assess([t['branch'] for t in r if t['schedule']==s])
            physical=True
        except ValueError:
            physical=False
        views=validate_storage(p,v)['status']=='checked'
        assert physical==(fault!='contact')
        assert views==(fault not in ('capacity','time'))
        try:
            join(p,v,r)
        except (KeyError,ValueError):
            print(fault,physical,views,False)
            continue
        raise AssertionError(fault)


def guardrails():
    for fault in ('film','initial','stream_clock','frame_clock','role1','role2'):
        p,v,r=fixture()
        if fault=='film':
            for role in ('first','second'):
                v[0][role][0]['frame']['anchors'][0]['film']=.1
        if fault=='initial':
            for stream in r:
                if stream['schedule']==1:
                    for row in stream['branch']['rows'][:2]:
                        row['level']+=1
        if fault=='stream_clock': r[0]['updates']=[12.]
        if fault=='frame_clock': v[0]['first'][1]['frame']['time_s']=12.
        if fault=='role1': v[0]['first'][0]['run']='unknown'
        if fault=='role2': v[1]['second'][0]['run']='unknown'
        try:
            join(p,v,r)
        except ValueError:
            continue
        raise AssertionError(fault)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    guardrails()
    labels()
    faults()
