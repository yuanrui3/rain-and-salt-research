"""Compare the compressed scan against direct, jointly feasible completions."""
from itertools import combinations,product
from pathlib import Path
from random import Random
import sys
from order import possible, PAIRS

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'contact'))
from gaps import possible as loss


def compare(pair,terminal):
    a,b = pair
    if a is None and b is None:
        return 'neither qualifies' if terminal else 'neither observed'
    if a is None or b is None:
        return ('B' if a is None else 'A')+(' alone qualifies' if terminal else ' alone observed')
    return 'same' if a==b else ('A' if a<b else 'B')


def direct(times,rows,span):
    answers = set()
    for values in product(*rows):
        first,last = [],[]
        for column in zip(*values):
            first.append(column.index('1') if '1' in column else None)
            start = len(column)
            while column[start-1]=='1':
                start-=1
            ok = start<=len(times)-3 and times[-1]-times[start]>=span
            last.append(start if ok else None)
        answers.add((compare(first,False),compare(last,True)))
    return answers


def test():
    joint = [{'00'},{'01','10'},{'11'},{'11'},{'11'}]
    ticks = [0,1,2,3,4]
    assert possible(ticks,joint)=={('A','A'),('B','B')}
    assert possible(ticks,[joint[0],PAIRS,*joint[2:]])=={
        ('A','A'),('B','B'),('same','same')}
    assert possible([*ticks,5],[{x} for x in ('00','10','01','11','11','11')])=={('A','B')}
    options = [set(s) for n in range(1,5) for s in combinations(sorted(PAIRS),n)]
    for tail in product(options,repeat=3):
        rows = [{'00'},*tail]
        t = ticks[:4]
        assert possible(t,rows)==direct(t,rows,2)
        confirmed = rows+[{'11'}]*3
        clock = [0,1,2,6,7,10,12]
        assert possible(clock,confirmed)==direct(clock,confirmed,5)
    rng = Random(3478)
    for _ in range(250):
        t = [0]
        for _ in range(rng.randrange(1,9)):
            t.append(t[-1]+rng.randint(1,5))
        rows = [{'00'}]+[rng.choice(options) for _ in t[1:]]
        span = rng.randint(0,t[-1]+2)
        exact = possible(t,rows,span)
        assert exact==direct(t,rows,span)
        idx = rng.randrange(1,len(rows))
        assert exact==set().union(*(possible(t,rows[:idx]+[{v}]+rows[idx+1:],span)
                                   for v in rows[idx]))
    # A terminal presence is a loss of absence. Check against the
    # single-channel contact rule on an irregular clock.
    for tail in product('01',repeat=7):
        values = ('0',*tail)
        labels = ''.join('RQ'[int(v)] for v in values)
        t = [0,1,4,5,9,11,12,16]
        [record] = loss(t,labels)
        [(_,finish)] = possible(t,[{v+v} for v in values])
        assert (finish=='same')==(record[0]=='bracket')
    sparse = [{'00'},{'10'},PAIRS,{'11'},{'11'},{'11'}]
    assert possible([0,1,2,3,6,7],sparse)=={('A','A'),('A','B'),('A','same')}
    assert possible([0,1,2,3,6,7],sparse,5)=={
        ('A','A'),('A','A alone qualifies'),('A','B alone qualifies'),('A','neither qualifies')}
    # Refining a tied baseline cannot force an order on identical traces.
    tied = [{'00'}]+[{'00','11'}]*399
    assert possible(list(range(400)),tied)=={
        ('neither observed','neither qualifies'),('same','same'),('same','neither qualifies')}
    for args in (([],[]),([0],[{'10'}]),([0,1],[{'00'}]),([0],[set()]),
                 ([0,0],[{'00'},{'11'}]),([0],[{'00'}],True),([0],[{'00'}],-1),
                 ([0,1],[{'00'},{'xx'}])):
        try:
            possible(*args)
        except ValueError:
            continue
        raise AssertionError('invalid record passed')


if __name__=='__main__':
    test()
    print('PASS paired visit order, joint completions and contact projection')
