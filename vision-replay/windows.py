"""O1c input path. One ordered segment, no suffix query, scoring or live I/O."""
from collections import deque
from dataclasses import dataclass, field
from align import audit, Camera, Prediction

MS = 1_000_000
SECOND = 1000*MS


@dataclass(frozen=True)
class Point:
    capture: int
    available: int
    run: int
    inner: tuple
    ordinal: int
    earliest_sof: int
    segment: object = field(compare=False,repr=False)


@dataclass(frozen=True)
class Gap:
    capture: int
    ordinal: int
    reason: str
    segment: object = field(compare=False,repr=False)


@dataclass(frozen=True)
class Slot:
    tick: int
    status: str
    anchor: object = None
    features: tuple = ()

    def current(self):
        if self.status != 'ready':
            raise ValueError('no observation')
        _,left,right = self.features[-1]
        return (left+right)/2


def continuous(previous, current):
    a,b,m = previous
    x,y,p = current
    return (m.big == p.big and all(
        new.frame == old.frame+1 and 40*MS <= new.eof-old.eof <= 60*MS
        for old,new in ((a,x),(b,y))))


class Window:
    """Feed events as available. The caller supplies the preassigned first slot."""
    def __init__(self, origin_ns):
        if type(origin_ns) is not int or origin_ns <= 0:
            raise ValueError('positive acquisition clock required')
        self.tick = origin_ns
        self.pending = {'narrow':{}, 'wide':{}}
        self.last = {}
        self.watermark = (0,0)
        self.segment = object()
        self.ordinal = -1
        self.run = 0
        self.previous = None
        self.history = deque()
        self.closed = False

    def _order(self, kind, row):
        if kind not in ('narrow','wide','model') or type(row) is not (
                Prediction if kind=='model' else Camera):
            raise ValueError('unexpected event type')
        old = self.last.get(kind)
        key = (row.logged,int(kind=='model'))
        if key < self.watermark:
            raise ValueError('arrival order')
        if old is not None and (row.frame<=old.frame or row.logged<=old.logged
                or row.eof<=old.eof or (kind=='model' and row.extra<=old.extra)
                or (kind!='model' and row.sof<=old.sof)):
            raise ValueError('stream reset or duplicate')
        self.last[kind] = row
        self.watermark = key

    def _break(self):
        self.history.clear()
        self.previous = None
        self.run += 1

    def _advance(self, m):
        self.ordinal += 1
        a = self.pending['narrow'].pop(m.frame,None)
        b = self.pending['wide'].pop(m.extra,None)
        if a is None or b is None:
            self._break()
            return 'missing'
        if audit([a],[b],[m])['accepted'] != 1:
            self._break()
            return 'invalid'
        triple = a,b,m
        if self.previous is not None and not continuous(self.previous,triple):
            self._break()
        self.previous = triple
        self.history.append(Point(m.eof,m.logged,self.run,tuple(m.lanes[1:3]),
                                  self.ordinal,min(a.sof,b.sof),self.segment))
        lower = m.eof-2*SECOND
        while len(self.history)>1 and self.history[1].capture <= lower:
            self.history.popleft()
        return 'ready' if self.history[0].capture<=lower else 'short_history'

    def feed(self, kind, row):
        """Return (slot receipts, evaluator point or gap for model messages). Never pass receipts to a model."""
        if self.closed:
            raise ValueError('segment ended')
        try:
            self._order(kind,row)
        except ValueError:
            self.closed=True
            raise
        if kind!='model':
            self.pending[kind][row.frame]=row
            return (),None
        status=self._advance(row)
        point=self.history[-1] if self.history else None
        emitted=[]
        while row.eof >= self.tick+50*MS:
            emitted.append(Slot(self.tick,'missed'))
            self.tick+=SECOND
        if row.eof >= self.tick:
            features=()
            if status=='ready':
                features=tuple((p.capture-row.eof,*p.inner) for p in self.history
                               if p.capture>row.eof-2*SECOND)
            emitted.append(Slot(self.tick,status,point,features))
            self.tick+=SECOND
        if point is None:
            point = Gap(row.eof,self.ordinal,status,self.segment)
        return tuple(emitted),point

    def finish(self,end_ns):
        """Censor only elapsed slots. The recording end must be supplied independently."""
        if self.closed or type(end_ns) is not int or end_ns < self.watermark[0]:
            raise ValueError('invalid end')
        self.closed=True
        return tuple(Slot(t,'missed' if t+50*MS<=end_ns else 'censored')
                     for t in range(self.tick,end_ns+1,SECOND))
