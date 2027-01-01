"""Local evaluator only. Match independently supplied image receipts before scoring."""
from dataclasses import dataclass
from support import Key


@dataclass(frozen=True)
class Capture:
    source: str
    segment: str
    main: int
    wide: int
    main_start: int
    main_end: int
    wide_start: int
    wide_end: int

    def validate(self):
        if any(type(s) is not str or not s.strip() for s in (self.source,self.segment)):
            raise ValueError('recording and segment required')
        # Python bool and integral floats compare equal to ints. Refuse both before lookup.
        if any(type(v) is not int or v<0 for v in
               (self.main,self.wide,self.main_start,self.main_end,self.wide_start,self.wide_end)):
            raise ValueError('integer camera fields required')
        if not (0<self.main_start<=self.main_end and 0<self.wide_start<=self.wide_end):
            raise ValueError('invalid exposure interval')


def join(source,keys,annotations):
    """keys come from one trusted bind call. annotations are (Capture, bit or None)."""
    if type(source) is not str or not source.strip() or type(keys) is not tuple or not keys:
        raise ValueError('source and complete roster required')
    seen=set()
    expected=[]
    for k in keys:
        if type(k) is not Key:
            raise ValueError('invalid replay key')
        k.validate()
        if k.segment!=keys[0].segment or k.tick in seen:
            raise ValueError('mixed segment or duplicate slot')
        seen.add(k.tick)
        v=k.image
        expected.append(None if v is None else Capture(source,k.segment,v.main,v.wide,
                        v.main_start,v.main_end,v.wide_start,v.wide_end))
    required=[x for x in expected if x is not None]
    if len(set(required))!=len(required):
        raise ValueError('reused image pair')
    found={}
    for item,y in annotations:
        if type(item) is not Capture:
            raise ValueError('missing capture identity')
        item.validate()
        if item in found:
            raise ValueError('duplicate annotation')
        if y is not None and (type(y) is not int or y not in (0,1)):
            raise ValueError('binary label or explicit null required')
        found[item]=y
    if set(found)!=set(required):
        raise ValueError('annotation roster differs from replay')
    return tuple((k,None if c is None else found[c]) for k,c in zip(keys,expected))
