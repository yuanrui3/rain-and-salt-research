"""Join two invented contact packets to eight two-role observations."""
from pathlib import Path
import sys
from storage_control import audit
from validate import require

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'contact'))
from witness import assess

WRITES = [[[2,'contact'],[6,'dummy']],[[6,'dummy']]]
ACTIONS = [[(2,'press'),(4,'lift')],[]]
UPDATES = [[12],[6,12]]


def keys():
    return {(s,h,c):f'run-{s}-{h}-{c}' for s in range(2) for h in range(2) for c in (1,2)}


def check_labels(actual,roles):
    require(actual==keys(),'run assignment')
    require(len(roles)==2 and all(labels==actual for labels in roles),'view run')


def join(plan,packets,streams):
    views = audit(plan,packets)
    require(plan['end_s']==12 and plan['updates']==UPDATES and plan['reset']=='same-start','clock or reset')
    require(plan['sites']=={'a':[1,0,4]} and plan['locked']['surface']=='ice','surface')
    for h,trace in enumerate(plan['histories']):
        require(trace['actions']==ACTIONS[h] and trace['weather']==[(12,'fixed')],'forcing or command')
    store = plan['storage']
    require(set(store['capacities'])=={1,2} and store['trace']=='contact' and store['writes']==WRITES,'traffic')
    require(len(streams)==8,'stream count')
    by_key={}
    for stream in streams:
        s=stream['schedule']
        require(type(s) is int and s in (0,1) and stream['updates']==UPDATES[s],'stream schedule')
        require(all(type(t) is int for t in stream['updates']),'physical clock')
        require(stream['reset']==plan['reset'],'stream reset')
        branch=stream['branch']
        h=('hit','miss').index(branch['command'])
        key=s,h,branch['capacity']
        require(key not in by_key,'duplicate stream')
        by_key[key]=stream
    roles = [{(v['schedule'],v['branch'],p['capacity']):v['run']
              for p in packets for v in p[role]} for role in ('first','second')]
    check_labels({k:r['run'] for k,r in by_key.items()},roles)
    for s in (0,1):
        result=assess([r['branch'] for k,r in by_key.items() if k[0]==s])
        require(result['end']==12 and result['storage']=='observed','short stream')
    expected=dict(build=plan['locked']['build'],object='wheel',event='pass1',site='a',
                  surface='ice',unit='um',forcing='fixed',other_actions='none')
    levels={}
    for packet in packets:
        cap=packet['capacity']
        for role in ('first','second'):
            for view in packet[role]:
                k=view['schedule'],view['branch'],cap
                stream=by_key[k]
                frame=view['frame']
                require(frame['state']==stream['state'],'state')
                require(type(frame['time_s']) is int and frame['time_s']==12,'frame clock')
                rows=stream['branch']['rows']
                require(rows[0]['level']==1000,'initial level')
                point,=frame['anchors']
                require(type(point['film']) in (int,float) and point['film']==0,'film')
                require(type(point['level_um']) is int and point['level_um']==rows[-1]['level'],'level')
                levels[k]=rows[-1]['level']
                for t,row in enumerate(rows):
                    require(row['identity']==expected,'identity')
                    events=[e for e in view['storage']['events'] if e[0]<=t]
                    live=[e[1] for e in events[-cap:]]
                    require(row['trace']==('contact' in live) and row['occupancy']==len(live),'retention')
                    victim=any(e[0]==t and e[2]=='contact' for e in events)
                    require((row['reason']=='capacity')==victim,'victim')
    return levels,{c:v['view']['full'] for c,v in views.items()}
