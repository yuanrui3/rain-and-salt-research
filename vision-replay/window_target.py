"""O1c evaluator only. Call on one complete segment after freezing features."""
from dataclasses import dataclass
from math import fsum
from windows import SECOND, MS, Gap


@dataclass(frozen=True)
class Target:
    status: str
    value: object = None
    count: int = 0
    overlap: int = 0
    started_by_decision: int = 0


def target(slot, points):
    if slot.status!='ready':
        return Target('no_input')
    a=slot.anchor
    # Require the actual anchor object from this pass, not merely a matching clock.
    index=next((i for i,p in enumerate(points) if p is a),None)
    if index is None:
        raise ValueError('wrong segment')
    end=a.capture+SECOND
    values=[]
    overlap=0
    started=0
    last=a
    for i in range(index+1,len(points)):
        p=points[i]
        if p.segment is not a.segment:
            raise ValueError('foreign evaluator point')
        if isinstance(p,Gap) or p.run!=a.run:
            return Target('gap')
        if p.ordinal!=last.ordinal+1 or not 40*MS<=p.capture-last.capture<=60*MS:
            raise ValueError('skipped or repeated evaluator point')
        if p.available<=last.available or p.capture<=last.capture:
            raise ValueError('evaluator order')
        if p.capture<=end:
            values.extend(p.inner)
            overlap+=int(p.capture<=a.available)
            started+=int(p.earliest_sof<=a.available)
        if p.capture>=end:
            if not values:
                raise ValueError('empty support')
            return Target('complete',fsum(values)/len(values),len(values)//2,overlap,started)
        last=p
    return Target('censored')
