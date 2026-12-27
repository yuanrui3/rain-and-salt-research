"""Prospective two-renderer comparison on shared, independently planned inputs."""
from quartet import CELLS,VISIBLE,audit
from validate import compare,require

# Film is not a geometric visibility test. Both supported and clear readings
# map to 'visible'. Preserve separate reasons for unavailable observations.
CLASSES={'visible','behind','outside','occluded','missing_sample','other_surface','depth_mismatch'}


def match(plan,first,second):
    """Check both locked roles, then join by history, schedule and site ID."""
    require(type(first) is list and type(second) is list,'expected two run lists')
    alt=plan['alternate_shader']
    require(alt!=plan['locked']['shader'],'identical shader roles')
    other=dict(plan,locked=dict(plan['locked'],shader=alt))
    left=audit(plan,first)
    right=audit(other,second)
    reference=plan['reference_visibility']
    require(type(reference) is dict and reference.keys()==left.keys(),'reference sites')
    frames=[{(r['branch'],r['schedule']):r['frame'] for r in runs} for runs in (first,second)]
    for cell in CELLS:
        # Require equal state, mask and physical fields inside a cell, even
        # at unavailable sites. A and B histories may differ from each other.
        compare(dict(mode='material',left=frames[0][cell],right=frames[1][cell]))
    sites={}
    common=[]
    for key in sorted(left):
        expected=reference[key]
        require(type(expected) is list and len(expected)==4 and
                all(type(v) is str and v in CLASSES for v in expected),'reference classes')
        for packet in (left,right):
            actual=['visible' if s in VISIBLE else s for s in packet[key][0]]
            require(actual==expected,'reference mismatch '+key)
        statuses,film,complete=left[key]
        require(left[key]==right[key],'inconsistent observations')
        sites[key]=dict(classes=statuses,film=film,complete=complete)
        if complete:
            common.append(key)
    full=len(common)==len(sites)
    return dict(sites=sites,common=common,count=len(common),full=full,gap=not full)


def validate_pair(plan,first,second):
    """Malformed packets and unmatched inputs cannot silently reduce support."""
    try:
        return {'status':'matched',**match(plan,first,second)}
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError,IndexError) as exc:
        return {'status':'invalid','reason':str(exc)}
