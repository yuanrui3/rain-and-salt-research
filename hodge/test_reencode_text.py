"""Reconcile the three tables and check the negative control in the text."""
from itertools import product
from audit_reencode import HERE,records


def check(text,data):
    info = records(data)
    one = info['scope','1']
    panel = info['scope','9']
    assert one==['102','43','102','0','8','0']
    assert panel==['90','55','90','0','8','0']
    assert 'caught all eight exchanges' in text
    assert '12 changed the input at another recorded time' in text
    assert 'Ninety exchanges remained indistinguishable' in text
    assert 'four strict reversals with unchanged Direct bytes' in text
    assert 'independent measurement' in text
    actual = [[w.strip() for w in row.strip('|').split('|')] for row in text.splitlines()
              if row.startswith('| ') and row.split('|')[-2].strip().isdigit()]
    target = []
    direct = info['field','12','analytic','out'][2]
    target.append(['The input slope array was identical',one[0]])
    target.append(['The input changed but Direct produced the same bytes',direct])
    target.append(['The input changed and all three codes produced different bytes from their originals',
                   str(int(one[1])-int(direct))])
    for t,m,s in product(('12','8'),('analytic','table','neural'),('out','in')):
        field = info['field',t,m,s]
        target.append([t,m,s,*field[1:5]])
    for m in ('analytic','table','neural'):
        total,_,_,method,consistent,admitted = info['pair','12',m,'in','Split','Cosine']
        assert method=='Direct'
        target.append([m,total,consistent,admitted])
    assert actual==target
    assert '| 11/12, 9/12 | 25/360 | 13/360 | Second |' in text
    assert '| 9/12, 11/12 | 25/360 | 37/360 | First |' in text
    fields = [list(map(int,v)) for k,v in info.items() if k[0]=='field']
    assert len(fields)==54 and all(a+b==145 and 0<=d<=b and c==s==all3==0
                                   for a,b,d,c,s,all3 in fields)
    assert sum(v[1] for v in fields)==1836 and sum(v[2] for v in fields)==142
    assert '1,836 of 7,830 placements' in text and 'bytes for 142' in text
    exceptions = {}
    for k,v in info.items():
        if k[0]!='pair':
            continue
        assert v[1:3]==['0','0']
        if v[-1]!='0':
            exceptions[k[1:]]=int(v[-1])
    assert exceptions=={('12',m,'in','Split','Cosine'):n for m,n in
                        [('analytic',1),('table',2),('neural',1)]}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    article = (HERE/'Replay.md').read_text(encoding='utf8')
    data = (HERE/'reencode.txt').read_text()
    check(article,data)
    main = HERE.parent/'PAPER.md'
    if not main.exists():
        main = HERE.parent/'Manuscript.md'
    article_line, = [x for x in main.read_text(encoding='utf8').splitlines() if '(hodge/Replay.md)' in x]
    assert 'ruled out all eight changes of winner' in article_line
    assert '102 exchanges unresolved' in article_line
    assert 'independent measurement' in article_line
    for token in ('caught all eight','Ninety exchanges','| 102 |','| 38 |',
                  '| analytic | 20','| 55 | 3 |','1,836','bytes for 142','13/360','37/360'):
        try:
            check(article.replace(token,'?'),data)
        except AssertionError:
            continue
        raise AssertionError(token)
    print('PASS 20 table rows, 54 field counts, third-code exceptions and ten altered statements')
