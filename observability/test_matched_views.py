"""Constructed comparisons only. The expected outcomes use the fixture design."""
from copy import deepcopy
from pathlib import Path
from itertools import permutations,product
from matched_views import validate_pair
from test_quartet import fixture
from quartet import audit

ORDER=((0,0),(1,0),(0,1),(1,1))
YES=(1,)*4
NO=(0,)*4


def example(film=(1,0,1,0),visible=YES,all_sites=False):
    p,a=fixture()
    p['alternate_shader']='f'*64
    ref={'a':['visible' if v else 'occluded' for v in visible]}
    if all_sites:
        for key,kind in zip('bcde',('visible','occluded','behind','outside')):
            ref[key]=[kind]*4
    else:
        p['sites']={'a':p['sites']['a']}
    p['reference_visibility']=ref
    for run in a:
        i=ORDER.index((run['branch'],run['schedule']))
        frame=run['frame']
        if not all_sites:
            frame['anchors']=frame['anchors'][:1]
        point=frame['anchors'][0]
        point['film']=film[i]
        if not visible[i]:
            point['sample']['depth_m']=2
    b=deepcopy(a)
    for run in b:
        run['frame']['shader']=p['alternate_shader']
        run['frame']['anchors'].reverse()
    return p,a,b


def expected(film,visible):
    # Known by construction. No projection, reader or packet output involved.
    cells={cell:(f,v) for cell,f,v in zip(ORDER,film,visible)}
    reasons=[]
    values=[]
    missing=[]
    for schedule in (0,1):
        for branch in (0,1):
            value,present=cells[branch,schedule]
            values.append(value)
            if present:
                reasons.append('supported' if value else 'zero_support')
            else:
                reasons.append('occluded')
                missing.append((branch,schedule))
    record=dict(classes=tuple(reasons),film=tuple(values),complete=not missing)
    return dict(status='matched',sites={'a':record},common=[] if missing else ['a'],
                count=int(not missing),full=not missing,gap=bool(missing))


def reject(p,a,b,why=None,separate=False):
    if separate:
        audit(p,a)
        audit(dict(p,locked=dict(p['locked'],shader=p['alternate_shader'])),b)
    result=validate_pair(p,a,b)
    assert result['status']=='invalid' and set(result)=={'status','reason'},result
    if why is not None:
        assert result['reason']==why,result


def census():
    patterns=list(product((0,1),repeat=4))
    count=0
    for f,v in product(patterns,repeat=2):
        p,a,b=example(f,v)
        found=validate_pair(p,a[::-1],b[1:]+b[:1])
        assert found==expected(f,v)
        count+=found['full']
    assert count==16
    p,a,b=example(all_sites=True)
    base=validate_pair(p,a,b)
    assert base['common']==['a','b'] and base['count']==2
    assert base['sites']['b']['classes']==('zero_support',)*4
    assert base['gap'] and not base['full']
    assert [base['sites'][k]['classes'][0] for k in 'cde']==['occluded','behind','outside']
    pairs=0
    for left,right in product(permutations(a),permutations(b)):
        assert validate_pair(p,list(left),list(right))==base
        pairs+=1
    assert pairs==576
    print('PASS 256 pattern pairs, 16 full, 240 incomplete, 576 order pairs')
    return len(patterns)**2,count,pairs


def negative():
    physical=visibility=0
    for i,role in product(range(4),(0,1)):
        for field,value in [('state','9'*64),('mask','8'*64),('heat_mm',-.7),('rime',.2),('film',.3)]:
            p,a,b=example()
            frame=(a,b)[role][i]['frame']
            if field in ('state','mask'):
                frame[field]=value
            else:
                frame['anchors'][0][field]=value
            reject(p,a,b,'changed '+('' if field in ('state','mask') else 'anchor ')+field,True)
            physical+=1
        for gap in ('occluded','missing_sample','other_surface','depth_mismatch'):
            p,a,b=example()
            point=(a,b)[role][i]['frame']['anchors'][0]
            if gap=='missing_sample':
                point['sample']=None
            elif gap=='other_surface':
                point['sample']['surface']='rock'
            else:
                point['sample']['depth_m']=2 if gap=='occluded' else 5
            reject(p,a,b,'reference mismatch a',True)
            visibility+=1
    assert (physical,visibility)==(40,32)
    print('PASS',physical+visibility,'individual changes accepted separately and rejected together')
    p,a,b=example()
    reject(p,b,a,'registration or rendering changed')
    reject(p,a,b[:-1],'missing cell')
    reject(p,a,b+[b[0]],'cell identity')
    reject(dict(p,alternate_shader=p['locked']['shader']),a,b,'identical shader roles')
    for ref in ({},{'a':['visible']*3},{'a':[1]*4},{'a':['invented']*4}):
        reject(dict(p,reference_visibility=ref),a,b)
    for field,value in [('actions',[(900,'lift'),(900,'press')]),('updates',[1,3600]),
                        ('weather',[(3600,'calm')]),('reset','other')]:
        packet=deepcopy(a)
        packet[0][field]=value
        reject(p,packet,b)
    for key,value in [('light','0'*64),('exposure_ev',3),('geometry','5'*64)]:
        packet=deepcopy(b)
        packet[0]['frame'][key]=value
        reject(p,a,packet)
    packet=deepcopy(a)
    packet[0]['frame']['camera']['size'][0]+=1
    reject(p,packet,b,'registration or rendering changed')
    p,a,b=example()
    b[0]['frame']['anchors'][0]['xyz_m']=[2,0,4]
    reject(p,a,b)
    p,a,b=example()
    b[0]['frame']['anchors']=[]
    reject(p,a,b,'anchor identities')
    p,a,b=example()
    for runs in (a,b):
        runs[0]['frame']['anchors'][0]['sample']=None
    reject(p,a,b,'reference mismatch a',True)
    p['reference_visibility']['a'][0]='missing_sample'
    result=validate_pair(p,a,b)
    assert result['status']=='matched' and result['count']==0 and result['gap']
    assert result['sites']['a']['classes'][0]=='missing_sample'
    assert result['sites']['a']['film'][0]==1
    b[0]['frame']['anchors'][0]['rime']=.25
    reject(p,a,b,'changed anchor rime',True)
    p,a,b=example(NO,NO)
    result=validate_pair(p,a,b)
    assert result==expected(NO,NO) and result['count']==0
    p,a,b=example(NO,YES)
    assert validate_pair(p,a,b)['full']
    # Even agreement by both shaders cannot override the reference.
    for runs in (a,b):
        runs[0]['frame']['anchors'][0]['sample']['depth_m']=2
    reject(p,a,b,'reference mismatch a',True)
    p,a,b=example()
    original=validate_pair(p,a,b)
    a[2]['frame']['state']='8'*64
    reject(p,a,b,'changed state',True)
    b[2]['frame']['state']='8'*64
    assert validate_pair(p,a,b)==original
    # Both shaders agree, yet the same physical history was relabeled
    # under the second schedule. Compare each packet with the plan.
    for packet in (a,b):
        packet[2]['frame']['history']='6'*64
    reject(p,a,b,'history identifier')
    print('PASS roles, plans, visibility, registration and physical evidence during gaps')
    return physical,visibility


def report_check(text,counts):
    rows=[[x.strip() for x in row.split('|')[1:-1]]
          for row in text.splitlines() if row.startswith('| ')][1:]
    total,full,orders,physical,visibility=counts
    assert [int(r[1]) for r in rows]==[total,orders,physical,visibility]
    assert rows[0][2]==f'{full} complete, {total-full} incomplete'
    assert rows[1][2]=='Identical reports'
    assert all(r[2]=='Each packet valid alone, comparison rejected' for r in rows[2:])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    counts=census()+negative()
    text=Path(__file__).with_name('MatchedViews.md').read_text()
    report_check(text,counts)
