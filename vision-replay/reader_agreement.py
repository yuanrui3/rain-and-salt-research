"""Check two local decoders on the same nonempty bytes. Return aggregate evidence only."""
from math import isfinite
import warnings
from align import extract

KINDS=('narrowRoadCameraState','wideRoadCameraState','modelV2')


def usable(values):
    return len(values)==4 and all(isfinite(p) and 0<=p<=1 for p in values)


def direct(events):
    for event in events:
        name=event.which()
        if name not in KINDS:
            continue
        field=getattr(event,name)
        head=(KINDS.index(name),field.frameId,field.timestampEof,event.logMonoTime,event.valid)
        if name=='modelV2':
            yield head+(field.frameIdExtra,field.big,usable(tuple(field.laneLineProbs)))
        else:
            yield head+(field.timestampSof,)


def adapted(events):
    order=[]
    def tracked():
        for e in events:
            name=e.which()
            if name in KINDS:
                order.append(KINDS.index(name))
            yield e
    streams=list(map(iter,extract(tracked())))
    for k in order:
        row=next(streams[k])
        head=(k,row.frame,row.eof,row.logged,row.valid)
        yield head+((row.extra,row.big,usable(row.lanes)) if k==2 else (row.sof,))


def compare(data,decode_reference,decode_candidate):
    if type(data) is not bytes or not data:
        raise ValueError('nonempty segment bytes required')
    with warnings.catch_warnings():
        warnings.simplefilter('error',RuntimeWarning)
        a=tuple(direct(decode_reference(data)))
        b=tuple(adapted(decode_candidate(data)))
    report={}
    for k,key in enumerate(('narrow','wide','model')):
        left=[x for x in a if x[0]==k]
        right=[x for x in b if x[0]==k]
        if not left or not right:
            raise ValueError('incomplete decoder coverage')
        report[key]=dict(reference=len(left),candidate=len(right),equal=left==right)
    report['per_stream_equal']=all(v['equal'] for v in report.values())
    report['interleaved_equal']=a==b
    return report
