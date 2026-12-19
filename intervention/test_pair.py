"""Constructed records, never sampled from game captures or research splits."""
from copy import deepcopy
import math
import pair as m
from test_calibrate import fixture,group
from test_validate import anchor,frame

CAL=m.cal.calibrate(*fixture())


def seal(branch):
    for which in ('left','right'):
        v=branch['views'][which]
        v['history']=m.digest(branch['history'])
        v['state'],v['mask']=m.fields(v)
    return branch


def branch(on):
    g=group(20)
    g['surface']='ice'
    history=dict(initial='e'*64,start_s=0,group=g,heater=[False,False,on],
                 blocks=[dict(seconds=1800,air_C=1,wind=2,rain=1),
                         dict(seconds=1620,air_C=-3,wind=3,rain=0),
                         dict(seconds=180,air_C=-1,wind=1,rain=0)],
                 steps=[[60]*30,[60]*27,[60]*3])
    ref=frame()
    ref['anchors']=[]
    data={}
    keys=['shared','physical','image','washout','clear','hidden','clipped','absent']
    for i,key in enumerate(keys):
        x=i-4
        z=2 if key=='hidden' else 4
        thickness=0. if key=='clear' or (key=='washout' and on) else (
                  .25 if on and key!='image' else 1.)
        a=anchor(key,[x,0,4],[50+10*x,40],z,thickness)
        a['heat_mm']=-thickness
        ref['anchors'].append(a)
        data[key]=dict(normal=[.6,0.,.8] if on else [0.,0.,1.],
                       rough=.25 if on else .5,
                       light=.125 if on and key!='physical' else .25,clipped=key=='clipped')
        if key=='absent':
            data[key]=None
        if thickness==0:
            data[key]=dict(normal=[0.,0.,1.],rough=.09,light=.0625,clipped=False)
    other=deepcopy(ref)
    other['shader']='a'*64
    return seal(dict(history=history,views=dict(mode='material',left=ref,right=other),signals=data))


def candidate(arms):
    out={}
    for arm in arms:
        for p in arm['views']['left']['anchors']:
            val=max(-p['heat_mm'],0.)
            out.setdefault(p['id'],[]).append(dict(raw=val,masked=val,material=deepcopy(arm['signals'][p['id']])))
    return out


def validate_bad(arms):
    errors=[]
    def reject(tag,mutate,bind=True):
        a,b=deepcopy(arms)
        mutate(b)
        if bind:
            seal(b)
        try:
            m.reference(a,b,2,CAL)
        except ValueError:
            errors.append(tag)
        else:
            raise AssertionError(tag)
    def update(name,value):
        return lambda b:b['history'].update({name:value})
    reject('start',update('initial','c'*64))
    reject('clock',update('start_s',1))
    reject('order',lambda b:b['history']['blocks'].__setitem__(slice(0,2),
           [dict(b['history']['blocks'][1],seconds=1800),dict(b['history']['blocks'][0],seconds=1620)]))
    reject('different forcing',lambda b:b['history']['blocks'][1].update(rain=.01))
    reject('subdivision',lambda b:b['history']['steps'].__setitem__(2,[90,90]))
    reject('bad total',lambda b:b['history']['steps'].__setitem__(2,[59,60,60]))
    reject('extra action',update('heater',[True,False,True]))
    reject('wrong slot',update('heater',[False,True,False]))
    reject('no action',update('heater',[False]*3))
    reject('wrong type',update('heater',[False,False,1]))
    reject('family',lambda b:b['history']['group'].update(family='other'))
    reject('site',lambda b:b['history']['group'].update(surface='other'))
    reject('stale history',update('initial','c'*64),False)
    def both(b,fun):
        for key in ('left','right'):
            fun(b['views'][key])
    for field,value in [('stage_mm',-76),('build','b'*64),('geometry','f'*64),
                        ('light','9'*64),('exposure_ev',3.),('time_s',7200)]:
        reject(field,lambda b:both(b,lambda f:f.update({field:value})))
    for d in ('state','mask'):
        reject('stale '+d,lambda b:both(b,lambda f:f.update({d:'9'*64})),False)
    reject('changed state within arm',lambda b:b['views']['right']['anchors'][0].update(heat_mm=-2))
    reject('shader',lambda b:b['views']['left'].update(shader='0'*64))
    reject('camera',lambda b:both(b,lambda f:f['camera'].update(size=[120,80])))
    def shift(f):
        p=f['anchors'][0]
        p['xyz_m'][0]+=.5
        p['sample']['pixel'][0]+=5
    reject('moved point',lambda b:both(b,shift))
    reject('missing ID',lambda b:both(b,lambda f:f['anchors'].pop()))
    reject('nonunit',lambda b:b['signals']['shared'].update(normal=[0.,0.,2.]))
    print('Rejected unmatched packets',len(errors))
    print(', '.join(errors))


def test():
    if not __debug__:
        raise RuntimeError('Assertions required')
    arms=branch(False),branch(True)
    frozen=m.reference(*arms,2,CAL)
    points={t.key:t for t in frozen[0]}
    assert [k for k,p in points.items() if p.joint]==['shared']
    assert points['washout'].route=='boundary' and points['clear'].route=='leakage'
    assert points['hidden'].route=='unobservable'
    assert points['physical'].light_change==0 and points['image'].thickness==(1.,1.)
    assert points['shared'].normal_change==(.6,0.,.8-1.)
    print('Constructed pairs only. Reference anchors',len(points),'joint',sum(t.joint for t in points.values()))
    for k,p in points.items():
        print(f'{k:10} {p.route:12} joint {p.joint!s:5} thickness change {p.thickness[1]-p.thickness[0]:+.2f}')
    labels=[]
    perfect=candidate(arms)
    def check(label,pred,direction=(),error=None):
        result=m.score(frozen,pred)
        assert result['eligible']==1 and result['directions']==direction
        if error is None:
            assert result['mae'] is None
        else:
            assert result['mae'][0]==error
        labels.append(label)
        return result
    perfect_score=check('perfect',perfect,('correct',),0.)
    assert perfect_score['mae']==(0.,)*4 and perfect_score['state_mae']==0.
    print('Perfect reference. Joint errors',perfect_score['mae'])
    weak=deepcopy(perfect)
    weak['shared'][1]=deepcopy(weak['shared'][0])
    lost=check('lost',weak,('lost',),.75)
    assert math.isclose(lost['mae'][1],math.sqrt(.4)) and lost['mae'][2:]==(.25,.125)
    print('Lost effect. Joint errors',' '.join(f'{v:.6f}' for v in lost['mae']))
    reverse=deepcopy(perfect)
    reverse['shared'].reverse()
    rev=check('reversed',reverse,('reversed',),1.5)
    assert rev['mae'][2:]==(.5,.25)
    print('Reversed effect. Joint errors',' '.join(f'{v:.6f}' for v in rev['mae']))
    stale=deepcopy(perfect)
    for k in ('washout','clear'):
        stale[k][1]['raw']=.5
    masked=check('stale',stale,('correct',),0.)
    assert masked['clear']==3 and masked['stale']==(2,0) and masked['state_mae']==.125
    print('Clear endpoints',masked['clear'],'stale before and after mask',masked['stale'])
    stale['clear'][1]['masked']=.25
    leaked=check('leak',stale,('correct',),0.)
    assert leaked['stale']==(2,1)
    print('Injected leak. Stale before and after mask',leaked['stale'])
    for mode in ('missing','nonfinite','missing material','clipped'):
        fail=deepcopy(perfect)
        if mode=='missing':
            del fail['shared']
        elif mode=='nonfinite':
            fail['shared'][0]['raw']=math.nan
        elif mode=='missing material':
            fail['shared'][1]['material']=None
        else:
            fail['shared'][1]['material']['clipped']=True
        result=check(mode,fail)
        assert result['missing']==('shared',) and not result['complete'] and result['stale'] is None
    print('Four incomplete candidates retained as failures. Eligible count stays one.')
    hidden=deepcopy(perfect)
    del hidden['hidden']
    result=check('hidden',hidden,('correct',),0.)
    assert result['state_missing']==('hidden',) and result['state_mae'] is None
    print('Missing hidden state withholds state aggregate. Joint selection unchanged.')
    for kind in ('washout','missing depth','no action effect'):
        ctrl,heated=deepcopy(arms)
        if kind=='washout':
            for side in ('left','right'):
                for p in heated['views'][side]['anchors']:
                    p.update(film=0.,heat_mm=0.)
            seal(heated)
        elif kind=='missing depth':
            for side in ('left','right'):
                for p in heated['views'][side]['anchors']:
                    p['sample']=None
        else:
            heated['views']=deepcopy(ctrl['views'])
            heated['signals']=deepcopy(ctrl['signals'])
            seal(heated)
        ref=m.reference(ctrl,heated,2,CAL)
        result=m.score(ref,candidate((ctrl,heated)))
        assert result['eligible']==0 and result['mae'] is None
        assert result['state_mae']==0.
        print(kind,'no joint score')
    validate_bad(arms)
    assert frozen==m.reference(*arms,2,CAL)
    print('Candidate variants',len(labels),'selection unchanged')


if __name__=='__main__':
    test()
