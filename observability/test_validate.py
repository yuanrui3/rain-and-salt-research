"""Hand-computed projections, including a 90 degree rotation."""
from copy import deepcopy
from validate import validate, DIGESTS


def anchor(key, xyz, pixel, depth, film=1, obj='ice'):
    return dict(id=key, xyz_m=xyz, heat_mm=-1, rime=.4, film=film,
                sample=None if pixel is None else dict(pixel=pixel, depth_m=depth, surface=obj))


def frame():
    return dict({key:format(i+1,'064x') for i,key in enumerate(DIGESTS)},
                surface='ice', time_s=3600, stage_mm=-114, exposure_locked=True, exposure_ev=2,
                camera=dict(size=[100,80],intrinsics=[40,40,50,40],center_m=[0,0,0],
                            world_to_camera=[[1,0,0],[0,1,0],[0,0,1]]),
                anchors=[anchor('a',[1,0,4],[60,40],4),
                         anchor('b',[0,0,4],[50,40],4,0),
                         anchor('c',[1,1,4],[60,50],2),
                         anchor('d',[0,0,-1],None,None),
                         anchor('e',[10,0,1],None,None)])


def packet():
    a,b = frame(),frame()
    b['shader'] = 'd'*64
    return dict(mode='material',left=a,right=b)


def check(label, pair, expected, eligible=()):
    result = validate(pair)
    assert result['status'] == expected, (label, result)
    if expected != 'invalid':
        assert result['eligible'] == list(eligible), (label,result)
        swapped = validate(dict(pair, left=pair['right'],right=pair['left']))
        assert swapped['eligible'] == result['eligible']
        assert swapped['leakage_controls'] == result['leakage_controls']
    print(label,expected,result.get('reason','') or len(result['eligible']))
    return result


def main():
    pair = packet()
    r = check('locked swap',pair,'usable',['a'])
    assert r['leakage_controls'] == ['b'] and r['shared'] == 5
    assert r['visibility'] == {s+' / '+s:1 for s in
                                ['supported','zero_support','occluded','behind','outside']}
    for label, mutate in [
        ('stage', lambda v:v.update(stage_mm=-76)),
        ('history', lambda v:v.update(history='a'*64)),
        ('clock', lambda v:v.update(time_s=3599)),
        ('exposure', lambda v:v.update(exposure_ev=3)),
        ('automatic exposure', lambda v:v.update(exposure_locked=False)),
        ('mask', lambda v:v.update(mask='a'*64)),
        ('state', lambda v:v.update(state='a'*64)),
        ('light', lambda v:v.update(light='a'*64)),
        ('build', lambda v:v.update(build='a'*64)),
        ('geometry', lambda v:v.update(geometry='a'*64)),
        ('surface', lambda v:v.update(surface='other')),
        ('variant', lambda v:v.update(shader=frame()['shader'])),
        ('calibration', lambda v:v['camera'].update(size=[112,80])),
        ('camera', lambda v:v['camera'].update(center_m=[1,0,0])),
        ('position', lambda v:v['anchors'][0].update(xyz_m=[2,0,8])),
        ('support', lambda v:v['anchors'][0].update(film=0)),
        ('physical state', lambda v:v['anchors'][0].update(rime=.1)),
        ('incomplete', lambda v:v['anchors'][0].pop('sample')),
        ('nonfinite', lambda v:v.update(exposure_ev=float('nan'))),
        ('invalid rotation', lambda v:v['camera']['world_to_camera'][2].__setitem__(2,-1)),
        ('duplicated anchor',lambda v:v['anchors'].append(v['anchors'][0])),
        ('bad pixel',lambda v:v['anchors'][0]['sample'].update(pixel=[61,40])),
    ]:
        q=deepcopy(pair)
        mutate(q['right'])
        check(label,q,'invalid')
    for label, value in [('occluded',dict(depth_m=2)),('depth_mismatch',dict(depth_m=5)),
                         ('other_surface',dict(surface='leaf')),('missing_sample',None)]:
        q=deepcopy(pair)
        if value is None:
            q['right']['anchors'][0]['sample']=None
        else:
            q['right']['anchors'][0]['sample'].update(value)
        r=check(label,q,'unobservable')
        assert r['visibility']['supported / '+label] == 1 and r['leakage_controls']==['b']
    q=packet()
    q['right']['anchors'][0]['id']='z'
    r=check('no shared positive',q,'unobservable')
    assert r['shared']==4 and r['left_only']==r['right_only']==1
    q['right']['anchors']=[]
    r=check('disjoint',q,'unobservable')
    assert r['shared']==0 and r['left_only']==5
    m=dict(mode='motion',left=frame(),right=frame())
    m['right']['camera']['center_m']=[1,0,0]
    m['right']['anchors']=[anchor('a',[1,0,4],[50,40],4)]
    check('lateral',m,'usable',['a'])
    m['right']['camera'].update(center_m=[0,0,0], world_to_camera=[[0,-1,0],[1,0,0],[0,0,1]])
    m['right']['anchors'][0]['sample']['pixel']=[50,50]
    check('quarter turn',m,'usable',['a'])
    m['right']=frame()
    check('stationary motion',m,'invalid')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
