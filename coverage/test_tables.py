"""Audit signs and magnitudes in the text against the recorded scores."""
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def parse(text):
    sizes = {'counts':5,'score':3,'terms':2,'change':1,'difference':2}
    result = {}
    for line in text.splitlines():
        tokens = line.split()
        n = sizes[tokens[0]]
        key = tuple(tokens[:-n])
        assert key not in result
        result[key] = tuple(map(D,tokens[-n:]))
    assert len(result)==51
    return result


def tables(data):
    def cell(*columns):
        return '| '+' | '.join(str(x) for x in columns)+' |'
    for mode in ('neural','analytic'):
        for source in ('reference','predicted'):
            for name in ('rough','normal'):
                lo,hi = [data['score',a,mode,name,source][0] for a in ('main','both')]
                delta = hi-lo
                sign = 'tie' if abs(delta)<=D('1e-9') else ('increase' if delta>0 else 'reverse')
                stored, = data['change',mode,name,source,sign]
                assert abs(stored-delta)<D('1e-14')
                yield cell(mode.title(),source.title(),name.title(),f'{lo:.9f}',
                           f'{hi:.9f}',f'{delta:+.9f}',sign)
    for arm in ('main','both','coarse'):
        c = data['counts',arm]
        assert all(x == int(x) for x in c)
        assert 0<=c[2]+c[3]<=c[1]<=c[0]<=656 and 0<=c[4]<=328
        yield cell(arm,*c)
    for mode in ('neural','analytic'):
        for name in ('rough','normal'):
            first,second = data['difference',mode,name]
            for i,d in enumerate((first,second)):
                direct = data['terms','both',mode,name][i]-data['terms','main',mode,name][i]
                assert abs(direct-d)<D('1e-16')
            yield cell(mode.title(),name.title(),*(f'{x*10**9:+.4f}' for x in
                                                (first,second,first+second)))


def check(text,data):
    rows = list(tables(data))
    assert len(rows)==15
    for row in rows:
        assert text.count(row)==1,row


def test():
    data = parse((HERE/'results.txt').read_text())
    doc = (HERE/'Results.md').read_text()
    check(doc,data)
    for idx in (2,3,8,14):
        row = list(tables(data))[idx]
        try:
            check(doc.replace(row,'?'),data)
        except AssertionError:
            continue
        raise AssertionError('missing comparison passed')
    print('PASS eight changes, three count rows, four contrasts and four omissions')


if __name__=='__main__':
    test()
