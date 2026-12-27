"""Synthetic zero-film endpoints only, with predictions kept out of eligibility."""
from copy import deepcopy
from dataclasses import replace
import math
from pathlib import Path
import test_pair as fixture
import pair
from clear_material import freeze,score


def setup():
    arms=fixture.branch(False),fixture.branch(True)
    plan=freeze(*arms,2,fixture.CAL,'tangent-A','shader-A')
    rows=[]
    for p in plan.controls:
        v=arms[p.branch]['signals'][p.key]
        base={'normal':v['normal'],'rough':v['rough']}
        row=dict(key=p.key,branch=p.branch,binding=p.binding)
        for stage in ('raw','delivered'):
            row[stage]=dict(deepcopy(base),origin=pair.digest([p.binding,stage]))
        rows.append(row)
    return arms,plan,rows


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('Accepted invalid control')


def check():
    arms,plan,rows=setup()
    frozen=pair.reference(*arms,2,fixture.CAL)
    assert [(p.key,p.branch) for p in plan.controls]==[('clear',0),('clear',1),('washout',1)]
    assert score(plan,rows)==score(plan,rows[::-1])
    assert score(replace(plan,controls=()),[]) is None
    covered=deepcopy(arms)
    for branch in covered:
        for view in (branch['views']['left'],branch['views']['right']):
            for anchor in view['anchors']:
                if anchor['film']==0:
                    anchor['film']=.25
                    anchor['heat_mm']=-.25
        fixture.seal(branch)
    none=freeze(*covered,2,fixture.CAL,'tangent-A','shader-A')
    assert none.controls==() and score(none,[]) is None
    changed=deepcopy(arms)
    for view in (changed[0]['views']['left'],changed[0]['views']['right']):
        for anchor in view['anchors']:
            if anchor['id']=='shared':
                anchor['film']=.75
    fixture.seal(changed[0])
    rebound=freeze(*changed,2,fixture.CAL,'tangent-A','shader-A')
    assert len(rebound.controls)==len(rows)
    reject(score,rebound,rows)
    mixed=deepcopy(rows)
    mixed[0]['binding']=rebound.controls[0].binding
    for stage in ('raw','delivered'):
        mixed[0][stage]['origin']=pair.digest([mixed[0]['binding'],stage])
    reject(score,rebound,mixed)
    counts=[]
    normal=[.6,0.,.8]
    for case in ('clean','common','suppressed','introduced','persistent','swap'):
        given=deepcopy(rows)
        if case=='common':
            for v in given[:2]:
                for stage in ('raw','delivered'):
                    v[stage]['rough']=.5
        if case in ('suppressed','persistent','swap'):
            given[2]['raw']['normal']=normal
        if case in ('introduced','persistent'):
            given[2]['delivered']['normal']=normal
        if case=='swap':
            given[1]['delivered']['normal']=normal
        cand=fixture.candidate(arms)
        for v in given:
            cand[v['key']][v['branch']]['material'].update({k:v['delivered'][k] for k in ('normal','rough')})
        old=pair.score(frozen,cand)
        assert old['complete'] and old['scored']==1 and old['mae']==(0.,)*4
        assert old['clear']==3 and old['stale']==(0,0) and old['state_mae']==0
        residuals,out=score(plan,given)
        n,r=out['normal'],out['rough']
        counts.append((n['raw'],n['delivered'],r['raw'],r['delivered']))
        if case=='common':
            assert r['persistent']==[('clear',0),('clear',1)]
            assert cand['clear'][1]['material']==cand['clear'][0]['material']
        if case=='persistent':
            assert n['persistent']==[('washout',1)]
        if case=='swap':
            assert n['suppressed']==[('washout',1)] and n['introduced']==[('clear',1)]
            assert n['persistent']==[]
            assert abs(residuals['washout',1][0][0]-math.degrees(math.acos(.8)))<1e-12
        print(case,*counts[-1])
    assert counts==[(0,0,0,0),(0,0,2,2),(1,0,0,0),(0,1,0,0),(1,1,0,0),(1,1,0,0)]
    note=Path(__file__).with_name('ClearMaterial.md').read_text()
    table=[tuple(map(int,line.split('|')[2:-1])) for line in note.splitlines()
           if line.startswith('| ') and 'Normal before' not in line]
    assert table==counts
    assert f'{plan.normal_bound} degrees and {plan.rough_bound} roughness units' in note
    probe=deepcopy(rows)
    v=probe[0]['raw']
    v['rough']+=plan.rough_bound
    assert score(plan,probe)[1]['rough']['raw']==0
    v['rough']=math.nextafter(v['rough'],1.)
    assert score(plan,probe)[1]['rough']['raw']==1
    v['normal']=[0.,0.,-1.]
    assert score(plan,probe)[0]['clear',0][0][0]==180
    for data in (rows[:2],rows+[rows[0]],rows+[dict(rows[0],key='extra')],
                 [dict(rows[0],branch=False),*rows[1:]]):
        reject(score,plan,data)
    for stage in ('raw','delivered'):
        for key,value in [('normal',[0.,0.,0.]),('normal',[0.,0.,math.inf]),
                          ('rough',math.nan),('rough',1.01)]:
            data=deepcopy(rows)
            data[0][stage][key]=value
            reject(score,plan,data)
    buffers=[(i,s) for i in range(3) for s in ('raw','delivered')]
    for idx,(i,s) in enumerate(buffers):
        for j,t in buffers[:idx]:
            bad=deepcopy(rows)
            bad[i][s],bad[j][t]=bad[j][t],bad[i][s]
            reject(score,plan,bad)
    # A payload-only move leaves origin tags in place. The reader sees a
    # different error and cannot distinguish it from a genuine prediction.
    moved=deepcopy(rows)
    a,b=moved[2]['raw'],moved[0]['delivered']
    a['rough']=.75
    assert score(plan,moved)[1]['rough']['suppressed']==[('washout',1)]
    a['rough'],b['rough']=b['rough'],a['rough']
    assert score(plan,moved)[1]['rough']['introduced']==[('clear',0)]
    swapped=deepcopy(rows)
    swapped[0]['binding'],swapped[1]['binding']=swapped[1]['binding'],swapped[0]['binding']
    reject(score,plan,swapped)
    for frame,shader in [('other','shader-A'),('tangent-A','other')]:
        reject(score,freeze(*arms,2,fixture.CAL,frame,shader),rows)
    broken=replace(fixture.CAL,values=tuple(v for v in fixture.CAL.values if v[0]!='rough'))
    reject(freeze,*arms,2,broken,'tangent-A','shader-A')
    for key in ('z','pixel','normal','rough'):
        # Use the calibration procedure itself to fail a control.
        for fault in ('absent','weak'):
            config=fixture.fixture()
            sample=config[-1][0]['observations']
            if fault=='absent':
                sample[key]=None
            else:
                sample[key]['positive']=0.
            failed=pair.cal.calibrate(*config)
            reject(freeze,*arms,2,failed,'tangent-A','shader-A')
        revised=replace(fixture.CAL,values=tuple((k,b*2 if k==key else b,s)
                                              for k,b,s in fixture.CAL.values))
        reject(score,freeze(*arms,2,revised,'tangent-A','shader-A'),rows)
    altered=deepcopy(arms)
    altered[0]['views']['left']['mask']='a'*64
    reject(freeze,*altered,2,fixture.CAL,'tangent-A','shader-A')
    for signal in (None,dict(arms[0]['signals']['clear'],clipped=True)):
        altered=deepcopy(arms)
        altered[0]['signals']['clear']=signal
        reject(freeze,*altered,2,fixture.CAL,'tangent-A','shader-A')
    print('PASS reference binding, both stages, thresholds and invalid records')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
