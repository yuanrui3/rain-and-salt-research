"""O1i synthetic single-transition diagnostic. Never emit an action or estimate a lane."""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Optional
from bridge import replay
from roster import Schedule, SECOND as S
from support_clock import membership, relevant

WIDTH = 50_000_000


@dataclass(frozen=True)
class Image:
    ordinal: int
    main: int
    wide: int
    main_start: int
    main_end: int
    wide_start: int
    wide_end: int
    available: int

    def envelope(self):
        return min(self.main_start,self.wide_start), max(self.main_end,self.wide_end)


@dataclass(frozen=True)
class Key:
    segment: str
    tick: int
    status: str
    image: Optional[Image]

    def validate(self):
        if (type(self.segment) is not str or not self.segment.strip() or type(self.tick) is not int
                or self.tick<=0 or type(self.status) is not str):
            raise ValueError('key fields')
        v = self.image
        if self.status in ('missing','invalid','missed','censored'):
            if v is not None:
                raise ValueError('unsupported image')
            return
        if (self.status not in ('ready','short_history') or type(v) is not Image
                or any(type(x) is not int or x<0 for x in vars(v).values())
                or not 0<v.main_start<=v.main_end<=v.available
                or not 0<v.wide_start<=v.wide_end<=v.available
                or abs(v.main_start-v.wide_start)>10_000_000
                or not self.tick<=v.main_end<self.tick+WIDTH):
            raise ValueError('image identity or clock')


def bind(schedule, narrow, wide, models, log_end):
    """Materialize a complete trusted synthetic roster before either predictor runs."""
    if schedule.excluded:
        raise ValueError('derive exclusions only from ordered receipts')
    declared = schedule.keys()
    n,w,m = map(tuple,(narrow,wide,models))
    ni,wi = ({r.frame:r for r in src} for src in (n,w))
    slots = tuple(slot for group,_ in replay(n,w,m,schedule.first_ns,log_end) for slot in group)
    if tuple((schedule.segment,s.tick) for s in slots)!=declared:
        raise ValueError('independent schedule disagreement')
    records = []
    for slot in slots:
        image = None
        if slot.anchor is not None:
            p = slot.anchor
            msg = m[p.ordinal]
            x,z = ni[msg.frame],wi[msg.extra]
            image = Image(p.ordinal,x.frame,z.frame,x.sof,x.eof,z.sof,z.eof,msg.logged)
            if (p.capture,p.available,p.earliest_sof)!=(x.eof,msg.logged,min(x.sof,z.sof)):
                raise ValueError('independent clock mismatch')
        k = Key(schedule.segment,slot.tick,slot.status,image)
        k.validate()
        records.append((k,slot.features))
    return tuple(records)


def predict(records, fn):
    """Only relative prefix features enter the callback. No keys, reference or suffix."""
    return tuple((k,fn(features) if k.status=='ready' else None) for k,features in records)


def aligned(keys,rows,reference=False):
    data = {}
    for key,value in rows:
        if type(key) is not Key:
            raise ValueError('invalid key')
        key.validate()
        if key in data:
            raise ValueError('duplicate')
        if reference:
            if value is not None and (type(value) is not int or value not in (0,1)):
                raise ValueError('nonbinary label')
        elif key.status=='ready':
            if type(value) not in (int,F) or not 0<=value<=1:
                raise ValueError('missing or invalid score')
        elif value is not None:
            raise ValueError('prediction on excluded input')
        data[key] = value
    if set(keys)!=set(data):
        raise ValueError('incomplete or altered roster')
    return tuple(data[k] for k in keys)


@dataclass(frozen=True)
class Evaluation:
    exclusions: tuple
    paired: tuple
    brier: Optional[F]
    obstructed: int
    misses: tuple
    recovery: tuple
    false_positives: Optional[tuple]
    censored: tuple

    def rate_delta(self):
        if self.false_positives is None:
            return None
        a,b = self.false_positives
        return F(a-b,len(self.recovery))


def evaluate(schedule,keys,candidate,comparator,reference,left,right,end,*,mode,limits=None):
    """Use externally sealed records. end is independent observation support, not log time."""
    if (type(keys) is not tuple or schedule.excluded or any(type(k) is not Key for k in keys)
            or tuple((k.segment,k.tick) for k in keys)!=schedule.keys()
            or any(type(t) is not int for t in (left,right,end)) or not 0<=left<right<=end):
        raise ValueError('invalid design')
    prev = None
    for k in keys:
        k.validate()
        if k.image is not None:
            q = k.image
            if prev and any(getattr(q,n)<=getattr(prev,n) for n in vars(q)):
                raise ValueError('image reset or duplicate')
            prev = q
    a,b = (aligned(keys,rows) for rows in (candidate,comparator))
    ref = aligned(keys,reference,True)
    errors = set()
    if end < right+2*S:
        errors.add('short observation')
    if mode=='instant' and limits is None:
        limits = (0,0)
    elif mode!='interval':
        raise ValueError('choose instantaneous main end or dual exposure')
    if limits is None:
        errors.add('unbounded timing')
    else:
        lead,tail = limits
        low,high = relevant(schedule.first_ns,S,WIDTH,lead,tail,left,right,2*S)
        if low<0 or high>=len(keys):
            errors.add('outside schedule')
    exclusions,paired,recovery = [],[],[]
    for i,(k,y) in enumerate(zip(keys,ref)):
        reasons = []
        if k.status!='ready':
            reasons.append(k.status)
        if y is None:
            reasons.append('unlabeled')
        image = k.image
        if image is None:
            if y is not None:
                raise ValueError('missing image has a label')
            if limits is None:
                exclusions.append(tuple(reasons))
                continue
            start,stop = k.tick-lead,k.tick+WIDTH-1+tail
        else:
            t = image.main_end
            start,stop = image.envelope() if mode=='interval' else (t,t)
            if limits is not None and (t-start>lead or stop-t>tail):
                raise ValueError('observed span exceeds declared bounds')
        possible,certain,state = membership(start,stop,left,right,2*S)
        if y is not None and (y!=state or stop>end):
            raise ValueError('label conflicts with time support')
        if image and state is None:
            reasons.append('ambiguous state')
        if k.status=='ready' and y is not None:
            paired.append(i)
        if possible:
            if not certain:
                reasons.append('ambiguous membership')
            if reasons:
                errors.update(reasons)
            else:
                recovery.append(i)
        exclusions.append(tuple(reasons))
    if not recovery:
        errors.add('no supported recovery')
    loss = sum(((a[i]-ref[i])**2-(b[i]-ref[i])**2 for i in paired),F())
    blocked = tuple(i for i in paired if ref[i])
    misses = tuple(sum(2*p[i]<1 for i in blocked) for p in (a,b))
    fp = None if errors else tuple(sum(2*p[i]>=1 for i in recovery) for p in (a,b))
    return Evaluation(tuple(exclusions),tuple(paired),loss/len(paired) if paired else None,
                      len(blocked),misses,tuple(recovery) if not errors else (),fp,tuple(sorted(errors)))
