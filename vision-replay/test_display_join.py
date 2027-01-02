"""Synthetic review cards. Report counts only. No reader, images, or real reviews."""
from dataclasses import replace
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from display_join import Segment, Channel, Picture, Display, Card, Answer, Panel, Origin, assess
from review_pair import Review, inventory
from test_label_join import SOURCE, PLAN, trial, annotate
from test_windows import fixture, MS
from video_index import Track, Stream, Decoded, Scope, Index


def main():
    if not __debug__:
        raise RuntimeError('assertions required')
    segment = Segment(SOURCE,2,PLAN,'left-file','right-file')
    keys, _ = trial(0,54)
    # Use the original camera clock, independent of prediction times.
    def make(role,asset,number,source=SOURCE,logger=2):
        scope = Scope(source,logger,role)
        rows = tuple(x for k,x in fixture(last=121) if k==role)
        indices = tuple(Index(number,i,x.frame,x.sof,x.eof,True,'fullHEVC')
                        for i,x in enumerate(rows))
        return Channel(Track(scope,number,asset), Stream(scope,rows),
                       Stream(scope,indices[::-1]), Decoded(scope,asset,len(rows)))
    left = make('narrow','left-file',8)
    right = make('wide','right-file',3)
    positions = (40,60,80,100,120)
    tokens = ('r','x','b','q','f')
    shown = tuple(Display(k,Picture('left-file',i),Picture('right-file',i))
                  for k,i in zip(tokens,positions))
    cards = tuple(Card((5000+i*1000)*MS,d) for i,d in enumerate(shown))
    known = tuple(annotate(i) for i in positions)
    truth = tuple(y for _,y in known)
    assert truth==(1,1,0,0,0)
    zero = (0,0)
    ratings = tuple(Review((v,v),zero,zero) for v in truth)
    answers = tuple(Answer(k,r) for k,r in zip(tokens,ratings))
    origin = Origin(SOURCE,2,'part-1')
    one = Panel('a',shown,answers,origin)
    two = Panel('b',shown[::-1],answers[::-1],origin)

    def run(s=segment, slots=keys, plan=cards, n=left, w=right, a=one, b=two):
        return assess(s,slots,plan,n,w,a,b)

    def reject(**kw):
        try:
            run(**kw)
        except ValueError:
            return
        raise AssertionError('accepted a mismatched roster')

    def labels(rows):
        return tuple(result.glass for _,result in rows)

    expected = run()
    assert labels(expected)==truth
    assert expected==run(plan=cards[::-1],a=two,b=one)
    identity = tuple(range(5))
    counts = [0,0,0]
    for order in permutations(identity):
        presented = tuple(replace(shown[i],token=k) for i,k in zip(order,tokens))
        judged = tuple(Answer(k,ratings[i]) for i,k in zip(order,tokens))
        a,b = Panel('a',presented,judged,origin), Panel('b',presented,judged,origin)
        # Deliberate loss of provenance before the existing inventory.
        unsafe = tuple((image,reply.review) for (image,_),reply in zip(known,judged))
        result = labels(inventory(SOURCE,keys,unsafe,unsafe))
        assert result==tuple(truth[i] for i in order)
        counts[0] += 1
        counts[1] += result==truth
        if order==identity:
            assert run(a=a,b=b)==expected
            counts[2] += 1
        else:
            reject(a=a,b=b)
        if order==(0,2,1,3,4):
            assert result==(1,0,1,0,0)
            reject(a=a)
            reject(plan=tuple(replace(c,planned=d) for c,d in zip(cards,presented)),a=a,b=b)
            # If display records falsely repeat the plan, the misplaced answers pass.
            assert labels(run(a=replace(one,answers=judged),b=replace(two,answers=judged)))==result
    assert counts==[120,12,1]
    first = shown[0]
    for d in (replace(first,narrow=first.wide,wide=first.narrow),
              replace(first,narrow=shown[1].narrow),
              replace(first,wide=Picture('right-file',40.0)),
              replace(first,wide=Picture('right-file',True))):
        bad = replace(one,displays=(d,*shown[1:]))
        reject(b=replace(bad,reviewer='b'))
        reject(plan=(replace(cards[0],planned=d),*cards[1:]),a=bad)
    for field,rows in (('displays',shown),('answers',answers)):
        reject(a=replace(one,**{field:rows[:-1]}))
        reject(a=replace(one,**{field:(*rows,rows[0])}))
    reject(plan=cards[:-1])
    reject(plan=(cards[1],*cards[1:]))
    reject(plan=(replace(cards[0],tick=float(cards[0].tick)),*cards[1:]))
    reject(slots=keys[1:])
    reject(b=one)
    reject(n=right,w=left)
    reject(s=replace(segment,source='another'))
    reject(s=replace(segment,logger_segment=8))
    reject(s=replace(segment,schedule=replace(PLAN,segment='2')))
    reject(s=replace(segment,wide_asset='left-file'))
    # Coherently swap both tracks, schedule and replay labels. Local names are reused.
    alt = Origin('other',4,'part-3')
    moved = dict(s=Segment('other',4,replace(PLAN,segment='part-3'),'left-file','right-file'),
                 slots=tuple(replace(k,segment='part-3') for k in keys),
                 n=make('narrow','left-file',8,'other',4),
                 w=make('wide','right-file',3,'other',4))
    reject(**moved)
    reject(**moved,a=replace(one,origin=alt))
    reject(**moved,b=replace(two,origin=alt))
    assert labels(run(**moved,a=replace(one,origin=alt),b=replace(two,origin=alt)))==truth
    for bad in (dict(source='other'),dict(logger_segment=4),dict(replay_segment='part-3'),
                dict(logger_segment=2.0),dict(logger_segment=True)):
        reject(a=replace(one,origin=replace(origin,**bad)))
        reject(b=replace(two,origin=replace(origin,**bad)))
    reject(n=replace(left,video=replace(left.video,count=121)))
    # Keep internal camera/index agreement while changing an exposure.
    def altered(column,value):
        def mutate(stream):
            return replace(stream,rows=tuple(replace(x,**{column:value}) if x.frame==50 else x
                                             for x in stream.rows))
        return replace(left,cameras=mutate(left.cameras),
                       indices=left.indices if column=='logged' else mutate(left.indices))
    reject(n=altered('sof',keys[0].image.main_start+1))
    reject(n=altered('logged',keys[0].image.available+1))
    # One missing key and one short history retain different review statuses.
    slots = (replace(keys[0],status='missing',image=None),
             replace(keys[1],status='short_history'),*keys[2:])
    reduced = replace(one,displays=shown[1:],answers=answers[1:])
    unknown = replace(answers[2],review=Review((0,None),zero,zero))
    blade = replace(answers[3],review=Review(zero,zero,(1,0)))
    other = Panel('b',shown[1:],(answers[1],unknown,blade,answers[4]),origin)
    rows = run(slots=slots,plan=cards[1:],a=reduced,b=other)
    assert tuple(k for k,_ in rows)==slots
    assert labels(rows)==(None,1,None,None,0)
    assert rows[0][1].flags==('unavailable',)
    assert 'glass_unknown' in rows[2][1].flags and 'blade_overlap' in rows[3][1].flags
    reject(slots=slots)
    print('PASS shared display permutations 120, unchanged labels 12, correctly bound 1')
    print('PASS separate receipt, scope, time, roster and ambiguity controls')
    print('PASS stale panels refused when another recording reuses all local card identities')
    print('LIMIT false display receipts can conceal changed judgments')


if __name__=='__main__':
    main()
