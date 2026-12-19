"""Synthetic engineering tests only. No captures or fitted game parameters."""
from copy import deepcopy
import math
import calibrate as c

# Dyadic values let equality probes hit the exact representable boundary.
Q={'z':2.**-15,'pixel':2.**-7,'state':2.**-11,'normal':2.**-8,
   'rough':2.**-14,'light':2.**-13}
SETTING='fixture-A'


def group(i):
    return dict(family=f'f-{i}',surface=f's-{i}',path=f'p-{i}',setting=SETTING)


def fixture():
    spec={k:dict(unit=u,rounding=Q[k],challenge=8*Q[k]) for k,u in c.UNITS.items()}
    fit=[]
    verify=[]
    for i in range(3):
        fit.append(dict(group(i),observations={k:(i+1)*q for k,q in Q.items()}))
        controls={}
        for k,q in Q.items():
            rec=dict(null=(i+2)*q,positive=(8-i)*q)
            if k in c.SIGNED:
                rec['negative']=-(7-i)*q
            controls[k]=rec
        verify.append(dict(group(10+i),observations=controls))
    return [SETTING,spec,fit,verify]


def example():
    return dict(group(20),same_surface=True,clipped=False,support=(.2,.5),
                residual={k:(4 if k in ('z','pixel') else 8)*q for k,q in Q.items()})


def run():
    if not __debug__:
        raise RuntimeError('Assertions required')
    args=fixture()
    cal=c.calibrate(*args)
    assert c.calibrate(SETTING,args[1],args[2][::-1],args[3][::-1])==cal
    assert {k:b for k,b,status in cal.values if status=='verified'}=={k:4*q for k,q in Q.items()}
    base=example()
    yes=c.eligible(cal,base)
    assert yes['joint'] and yes['direction']=='increase'
    print('Synthetic calibration only. Six channels verified. Reversed group order agrees.')
    print('Inputs at the geometric bounds pass. A signal at its bound is unresolved.')
    probes=0
    trials=0
    for k,q in Q.items():
        for mode in ('missing fit','missing check','null','weak','tiny','wrong sign'):
            if mode=='wrong sign' and k not in c.SIGNED:
                continue
            _,spec,fit,chk=fixture()
            r=chk[2]['observations'][k]
            if mode=='missing fit':
                fit[1]['observations'][k]=None
            elif mode=='missing check':
                r['positive']=None
            elif mode=='null':
                r['null']=math.nextafter(4*q,math.inf)
            elif mode=='weak':
                r['positive']=4*q
            elif mode=='tiny':
                spec[k]['challenge']=4*q
            else:
                r['negative']=8*q
            tested=c.calibrate(SETTING,spec,fit,chk)
            failed=[key for key,b,status in tested.values if status!='verified']
            assert failed==[k],(k,mode)
            target=c.eligible(tested,base)
            assert target[k]=='unavailable'
            if k in ('normal','rough'):
                assert target['joint']
            else:
                assert not target['joint']
            probes+=1
        x=deepcopy(base)
        x['residual'][k]=4*q
        at=c.eligible(cal,x)
        x['residual'][k]=math.nextafter(4*q,math.inf)
        above=c.eligible(cal,x)
        if k in ('z','pixel'):
            assert at['joint'] and above['route']=='unobservable' and not above['joint']
        else:
            assert at[k]=='below bound' and above[k]=='resolved'
        x['residual'][k]=None
        assert c.eligible(cal,x)[k]=='unavailable'
        trials+=3
    print('Isolated channel failures',probes,'boundary and missing probes',trials)
    scenarios=[
        ('observable',{},{}),
        ('below image bound',{},dict(light=0.)),
        ('state only',{},dict(normal=0.,rough=0.,light=0.)),
        ('image only',{},dict(state=0.,normal=0.,rough=0.)),
        ('negative action',{},dict(state=-8*Q['state'],rough=-8*Q['rough'])),
        ('absent signal',{},dict(light=None)),
        ('clipped',dict(clipped=True),{}),
        ('occlusion',{},dict(z=-5*Q['z'])),
        ('other surface',dict(same_surface=False),{}),
        ('wet to clear',dict(support=(.3,0.)),{}),
        ('clear to wet',dict(support=(0.,.4)),{}),
        ('both clear',dict(support=(0.,0.)),{})]
    routes=['shared']*7+['unobservable']*2+['boundary']*2+['leakage']
    print('Reference fixture      state          material route   image          joint')
    for i,(name,edits,res) in enumerate(scenarios):
        x=example()
        x.update(edits)
        x['residual'].update(res)
        out=c.eligible(cal,x)
        assert out['route']==routes[i]
        assert out['joint']==(i in (0,4))
        if i==4:
            assert out['direction']=='decrease'
        if i in (5,6,7,8):
            assert out['light']=='unavailable'
        print(f"{name:22} {out['state']:14} {out['route']:16} {out['light']:14} {out['joint']}")
    bad=0
    def reject(op,*a):
        nonlocal bad
        try:
            op(*a)
        except ValueError:
            bad+=1
        else:
            raise AssertionError('invalid input accepted')
    for k in c.AXES:
        x=fixture()
        x[3][0][k]=x[2][2][k]
        reject(c.calibrate,*x)
        x=example()
        x[k]=args[3][1][k]
        reject(c.eligible,cal,x)
    x=fixture()
    x[3][0]['setting']='different'
    reject(c.calibrate,*x)
    x=fixture()
    x[2].pop()
    reject(c.calibrate,*x)
    x=fixture()
    x[2][0]=x[2][1]
    reject(c.calibrate,*x)
    for k in c.UNITS:
        x=fixture()
        x[1][k]['unit']='unknown'
        reject(c.calibrate,*x)
        x=fixture()
        x[2][1]['observations'][k]=float('nan')
        reject(c.calibrate,*x)
    for record in (dict(setting='different'),dict(candidate_score=0.),
                   dict(support=(-1.,0.)),dict(clipped=0)):
        reject(c.eligible,cal,dict(example(),**record))
    for k,val in [('light',math.inf),('pixel',-.01),('normal',-1.),('z',True)]:
        x=example()
        x['residual'][k]=val
        reject(c.eligible,cal,x)
    print('Rejected invalid inputs',bad)
    print('No actual depth tolerance, visibility, action effect or appearance ranking inferred.')


if __name__=='__main__':
    run()
