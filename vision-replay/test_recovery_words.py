"""Independent slot expectations for the paired recovery record. Invented data only."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recovery_words import event, tally
from review_pair import Review
from test_label_join import PLAN, SOURCE, S, MS, trial, annotate, reject
from test_review_score import run, sheet, T, A, B


def measure(keys, rows, end=9*S):
    return event(SOURCE, PLAN, keys, *rows, T-1, T, end, limits=(4*MS, 0))


def checked(keys, rows, end=9*S):
    panel, result = measure(keys, rows, end)
    assert (panel, result.evaluation) == run(keys, rows, end=end)
    return result


def shift(keys, images, offset):
    stop = 6*S + offset*MS
    times = dict(main_start=stop-4*MS, wide_start=stop-4*MS, main_end=stop, wide_end=stop)
    later = replace(keys[1].image, **times, available=stop+25*MS)
    ks = (keys[0], replace(keys[1], image=later), *keys[2:])
    ims = (images[0], replace(images[1], **times), *images[2:])
    return ks, ims


def complete(keys, images, shifted):
    if shifted:
        keys, images = shift(keys, images, 40)
        truth, positions = (1,0,0,0,0), (1,2,3)
    else:
        truth, positions = (1,1,0,0,0), (2,3)
    reviews = tuple((im, Review((y,y),(0,0),(0,0))) for im,y in zip(images,truth))
    vectors = list(product((0,1), repeat=5))
    events = []
    for a,b in product(vectors, repeat=2):
        rows = (reviews, reviews, tuple(zip(keys,a)), tuple(zip(keys,b)))
        item = checked(keys, rows)
        expected = tuple(''.join(str(v[i]) for i in positions) for v in (a,b))
        assert item.evaluation.recovery == positions and item.words == expected
        errors = [sum(t != s for t,s in zip(truth,v)) for v in (a,b)]
        assert item.evaluation.brier == F(errors[0]-errors[1],5)
        assert item.evaluation.misses == tuple(
            sum(t and not s for t,s in zip(truth,v)) for v in (a,b))
        assert item.evaluation.false_positives == tuple(w.count('1') for w in expected)
        events.append(item)
    total, cells, reasons = tally(iter(events))
    n = len(positions)
    possible = [''.join(x) for x in product('01', repeat=n)]
    assert total == 1024 and not reasons
    assert cells == {(n,x,y): 2**(2*(5-n)) for x in possible for y in possible}
    print('PASS observations', n, 'paired cells', len(cells), 'per cell', min(cells.values()))
    return events


def schedules(keys, images):
    reasons = Counter()
    def generate():
        for cases in product('agbxsm', repeat=5):
            current = tuple(replace(k,status='short_history') if x=='s' else
                            replace(k,status='missing',image=None) if x=='m' else k
                            for k,x in zip(keys,cases))
            item = checked(current, sheet(current,images,cases))
            ready = cases[1]!='m' and cases[2] in 'ag' and cases[3] in 'ag'
            if ready:
                assert item.words == ('10','01') and item.evaluation.rate_delta()==0
            else:
                assert item.words is None and item.evaluation.censored
                causes = item.evaluation.censored
                reasons[causes] += 1
                if cases[1]=='m':
                    assert {'missing','ambiguous membership','unlabeled'} <= set(causes)
            yield item
    total, cells, groups = tally(generate())
    assert total == 6**5 == sum(cells.values())+sum(groups.values())
    assert cells == {(2,'10','01'):6*5*2*2*6}
    assert groups == reasons and sum(groups.values())==7056
    print('PASS scheduled', total, 'scored', sum(cells.values()), 'unresolved', sum(groups.values()))


class ChangingRows:
    def __init__(self, first, second):
        self.reads = 0
        self.first, self.second = first, second

    def __iter__(self):
        self.reads += 1
        return iter(self.first if self.reads == 1 else self.second)


def controls(keys, images):
    p,q,a,b = sheet(keys,images,'aagaa')
    baseline = checked(keys,(p,q,a,b))
    assert baseline.words == ('10','01')
    assert measure(keys,(p[::-1],q,a,b))[1] == baseline
    assert measure(keys,(p,q[::-1],a[::-1],b[2:]+b[:2]))[1] == baseline
    swapped = checked(keys,(p,q,b,a))
    assert swapped.words == baseline.words[::-1]
    assert swapped.evaluation.brier == -baseline.evaluation.brier
    assert measure(keys,(p,q,iter(a),iter(b)))[1] == baseline
    ca, cb = ChangingRows(a,b[::-1]), ChangingRows(b,a[::-1])
    assert measure(keys,(p,q,ca,cb))[1] == baseline and ca.reads == cb.reads == 1
    below, tie, above = F(499,1000), F(1,2), F(501,1000)
    x = tuple(zip(keys,(1,1,tie,below,0)))
    y = tuple(zip(keys,(1,1,above,tie,0)))
    assert checked(keys,(p,q,x,y)).words == ('10','11')
    changed = replace(keys[2],image=replace(keys[2].image,available=keys[2].image.available+1))
    changed.validate()
    for bad in (a[:-1], a[:-1]+a[:1], (*a[:2],(changed,A[2]),*a[3:])):
        reject(measure, keys, (p,q,bad,b))
        reject(measure, keys, (p,q,a,bad))
    reject(measure, keys, (p,q[:-1],a,b))
    early = checked(keys,sheet(keys,images,'aaaab'),end=T+2*S-1)
    assert early.words is None and 'short observation' in early.evaluation.censored
    mixed, captures = shift(keys,images,27)
    crossing = checked(mixed,sheet(mixed,captures,'abaaa'))
    assert crossing.words is None
    assert {'ambiguous state','ambiguous membership'} <= set(crossing.evaluation.censored)
    reject(checked, mixed, sheet(mixed,captures,'aaaaa'))
    reject(replace_invalid, baseline)
    # Matching individual histograms can conceal disagreement on every event.
    def pair(v,w):
        return checked(keys,(p,q,tuple(zip(keys,[v]*5)),tuple(zip(keys,[w]*5))))
    same = (pair(0,0),pair(1,1))
    opposite = (pair(0,1),pair(1,0))
    for arm in (0,1):
        for group in (same,opposite):
            assert Counter(x.words[arm] for x in group) == {'00':1,'11':1}
    assert tally(same)[1] == {(2,'00','00'):1,(2,'11','11'):1}
    assert tally(opposite)[1] == {(2,'00','11'):1,(2,'11','00'):1}
    assert tally(same+same)[1] == {(2,'00','00'):2,(2,'11','11'):2}
    print('PASS coupling, censoring, threshold, key binding, reorder and single read controls')


def replace_invalid(item):
    return replace(item,words=('11','01'))


def main():
    keys, _ = trial(0,54)
    images = tuple(annotate(i)[0] for i in (40,60,80,100,120))
    two = complete(keys,images,False)
    three = complete(keys,images,True)
    total, counts, reasons = tally(two+three)
    assert total == 2048 and len(counts) == 80 and not reasons
    schedules(keys,images)
    controls(keys,images)


if __name__ == '__main__':
    assert __debug__
    main()
