"""O1aj. Invented decoder collisions, without installing or invoking a native reader."""
from pathlib import Path
import sys
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import audit, extract
from decoder_contract import compare_strict
from reader_agreement import compare
from test_reader_agreement import build

DATA = b'invented'


def decoder(events):
    def read(raw):
        assert raw is DATA
        return iter(events)
    return read


def expected(changed=None, order=True):
    result = {role: dict(reference=3, candidate=3, equal=role != changed)
              for role in ('narrow', 'wide', 'model')}
    return dict(result, kind_order_equal=order, per_stream_equal=changed is None,
                interleaved_equal=order and changed is None)


def check_pair(a, b, want, *, collision=False):
    old = compare(DATA, decoder(a), decoder(b))
    prior = expected() if collision else want
    assert old == {k:v for k,v in prior.items() if k != 'kind_order_equal'}
    strict = compare_strict(DATA, decoder(a), decoder(b))
    assert strict == want
    for role in ('narrow','wide','model'):
        assert type(strict[role]['equal']) is bool
        assert all(type(strict[role][k]) is int for k in ('reference','candidate'))
    assert all(type(strict[k]) is bool for k in ('per_stream_equal','kind_order_equal',
                                                'interleaved_equal'))


def refuse(left, right, kind=ValueError, data=DATA):
    try:
        compare_strict(data,left,right)
    except kind:
        return
    raise AssertionError('unexpected acceptance')


def either_side(bad, kind=ValueError):
    good = decoder(list(build()))
    refuse(bad,good,kind)
    refuse(good,bad,kind)


def field(i, key, value):
    rows = list(build())
    event = rows[i]
    body = event if key in ('valid','logMonoTime') else getattr(event,event.which())
    setattr(body,key,value)
    return rows


def scalar_checks():
    for i in (0,1,2):
        for key in ('frameId','timestampEof','logMonoTime',
                    'frameIdExtra' if i == 2 else 'timestampSof'):
            limit = 2**(32 if key.startswith('frameId') else 64)
            for value in (0, limit-1):
                check_pair(field(i,key,value),field(i,key,value),expected())
            for value in (-1,limit):
                either_side(decoder(field(i,key,value)))
            for value in (True,1.0):
                plain = decoder(field(i,key,1))
                malformed = decoder(field(i,key,value))
                assert compare(DATA,plain,malformed)['interleaved_equal']
                refuse(plain,malformed)
                refuse(malformed,plain)
    for i,key in ((0,'valid'),(1,'valid'),(2,'valid'),(2,'big')):
        for flag in (False,True):
            check_pair(field(i,key,flag),field(i,key,flag),expected())
            for other in (int(flag),float(flag)):
                correct = decoder(field(i,key,flag))
                wrong = decoder(field(i,key,other))
                assert compare(DATA,correct,wrong)['interleaved_equal']
                refuse(wrong,correct)
                refuse(correct,wrong)
    zero = field(0,'timestampSof',0)
    counts = audit(*extract(zero))
    assert counts['accepted']==2 and counts['reasons_nonexclusive']=={'clock_narrow':1}


def lane_checks():
    def lanes(values):
        return field(2,'laneLineProbs',values)
    check_pair(list(build()),lanes([1,1,0,0]),expected())
    for a,b in (([0,1,0],[0,1,0,float('nan')]), ([1,0,1],[1,2,1]), ([],[0])):
        for x,y in ((a,b),(b,a)):
            check_pair(lanes(x),lanes(y),expected('model'),collision=True)
    check_pair(lanes([]),lanes([]),expected())
    check_pair(lanes([0,-1,1,0]),lanes([1,0,1,float('inf')]),expected())
    for invalid in (True,False,'0',[0],(0,),None):
        either_side(decoder(lanes([0,1,0,invalid])))
        either_side(decoder(lanes([2,invalid])))  # no early exit after the first bad value
    for invalid in ('', b'', bytes(4), bytearray(4), memoryview(bytes(4)), {0,1}, {}):
        either_side(decoder(lanes(invalid)))


def failure_checks():
    def early(raw):
        warnings.warn('construction',RuntimeWarning)
        return build()
    def late(raw):
        yield from build()
        warnings.warn('after prefix',RuntimeWarning)
    def broken(raw):
        yield from build()
        raise RuntimeError('after prefix')
    either_side(early,RuntimeWarning)
    either_side(late,RuntimeWarning)
    either_side(broken,RuntimeError)
    for i in (0,1,2):
        either_side(decoder([e for k,e in enumerate(build()) if k%3!=i]))
    rows = list(build())
    del rows[-1].modelV2.big
    either_side(decoder(rows),AttributeError)
    refuse(decoder([]),decoder([]),data=b'')


def check():
    if not __debug__:
        raise RuntimeError('assertions required')
    original = list(build())
    check_pair(original,list(build()),expected())
    check_pair(original,field(0,'timestampSof',51),expected('narrow'))
    tied = original.copy()
    tied[0],tied[1] = tied[1],tied[0]
    check_pair(original,tied,expected(order=False))
    adjacent = original[::3]+original[1::3]+original[2::3]
    flipped = adjacent.copy()
    flipped[0],flipped[1] = flipped[1],flipped[0]
    check_pair(adjacent,flipped,expected('narrow'))
    scalar_checks()
    lane_checks()
    failure_checks()
    print('PASS projection collisions, order, unsigned bounds, warning and failure controls')


if __name__=='__main__':
    check()
