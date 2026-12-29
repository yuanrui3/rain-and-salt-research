"""Tie signed tables and counts in the article to their two denominators."""
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(text, actions, orders):
    a = [s.split() for s in actions.splitlines()]
    labels = [''.join(p) for p in product('-0+', repeat=2)]
    assert a[0][2:] == labels
    assert a[-2:] == [['changed',k,'0'] for k in ('10','60')]
    table = {(k,i):dict(zip(labels,map(int,v),strict=True)) for k,i,*v in a[1:-2]}
    assert len(table)==12
    sizes = {'+':486,'-':22,'0':4}
    for k in ('resolved','2','10','60'):
        for i,n in sizes.items():
            row = table[k,i]
            assert min(row.values())>=0 and sum(row.values())==n
            if k != 'resolved':
                assert row['--']==n-(15 if i=='-' else 0)
                assert row['-0']==(15 if i=='-' else 0)
    assert table['resolved','+']['--']==431 and table['resolved','+']['0-']==55
    assert table['resolved','-']['--']==7 and table['resolved','-']['-0']==15
    assert table['resolved','0']['--']==4
    b = [s.split() for s in orders.splitlines()]
    for k in ('2','10','60'):
        assert ['exact_then_band',k,'0','15','0','15'] in b
    assert ['unresolved_same_sign_then_doubled','wet','55','55'] in b
    assert ['unresolved_same_sign_then_doubled','cold','0','0'] in b
    for sign,group in [('+','Positive'),('-','Negative'),('0','Unresolved')]:
        cells = []
        for k in ('2','10','60'):
            (minus, zero, plus), = [list(map(int,r[2:])) for r in b if r[:2]==[k,sign]]
            assert zero==0 and minus+plus==sizes[sign]
            cells.append(f'{minus} / {plus}')
        assert '| '+' | '.join([group,str(sizes[sign]),*cells])+' |' in text
    assert ['60','+','18','0','468'] in b and '18 reversals' in text
    for phrase in ('497 nights','on 431 nights','other 55','other 15','on all 512 nights'):
        assert phrase in text


if __name__ == '__main__':
    raw = [(HERE/name).read_text() for name in ('Direction.md','direction.txt','order-sign.txt')]
    check(*raw)
    for j,x,y in [(0,'18 / 468','17 / 469'),(0,'497 nights','496 nights'),
                  (1,'changed 10 0','changed 10 1'),(1,'431','430'),
                  (2,'wet 55 55','wet 55 54'),(2,'60 + 18 0 468','60 + 17 0 469')]:
        altered = raw.copy()
        assert altered[j].count(x)==1
        altered[j] = altered[j].replace(x,y)
        try:
            check(*altered)
        except AssertionError:
            continue
        raise AssertionError('corruption accepted')
    print('PASS action and interaction counts, table and six mutations')
