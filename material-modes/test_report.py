"""Exercise both report readers with synthetic fixtures."""
from test_score import example
from score import compare
from report import render
from check_report import check


def run():
    ref,net,lut,records = example()
    first = compare(ref,net,lut,records)
    text = render(first)
    check(first,text,records)
    for note in (text.replace('Network |','Table |',1),
                 text.replace('normal','different',1) if 'normal' in text else text.replace('Normal','Other'),
                 text.replace('6,906,894','6,906,893'),
                 text.replace('The table had smaller','The network had smaller'),
                 text.replace('The table wins','The network wins')):
        try:
            check(first,note,records)
        except AssertionError:
            continue
        raise AssertionError('accepted altered article')
    for raw in (first.replace('cases all','cases one'),first.replace('decision all','decision bad'),
                first+'unexpected\n',first.replace('normal difference','normal neural')):
        try:
            check(raw,text,records)
        except AssertionError:
            continue
        raise AssertionError('accepted altered rows')
    for a,b in [('neural','neural'),('lookup','lookup'),('lookup','neural')]:
        patches = {'neural':net,'lookup':lut}
        data = {'neural':records[a].replace(a,'neural'),'lookup':records[b].replace(b,'lookup')}
        raw = compare(ref,patches[a],patches[b],data)
        check(raw,render(raw),data)
    print('PASS invented table, reverse and tie reports and nine rejected changes')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
