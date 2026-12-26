"""Invented successful, oversized and obstructed tables. No pond inputs."""
from order_score import Summary,describe
from check_choice_text import check,paragraphs


def reject(*args):
    try:
        check(*args)
    except (AssertionError,ValueError):
        return
    raise AssertionError('Inconsistent article accepted')


def example(n,cap):
    rows = [Summary('original',2,4,None,(1,0,None)),
            Summary('separate',3,8,None,(2,1,(0,(2,0,1),2,3))),
            Summary('paired',n,None if n is None else (n-1)*4,
                    (1,(3,5)) if n is None else None,(3,2,(0,(2,0),2,3)))]
    return describe(rows,3,cap)


cases = [(4,4,'paired condition fits'),(4,3,'exceeding'),(None,4,'No partition')]
total = 0
for n,cap,word in cases:
    text = example(n,cap)
    p,g = paragraphs(text)
    check(text,p,g)
    assert word in p
    for edit in ('',p+p,p.replace(word,'incorrect'),p+' Extra claim.'):
        reject(text,edit,g)
        total += 1
    for edit in ('',g+g,g.replace('1 and 2','1 and 0'),g.replace('pulse','pulses')):
        reject(text,p,edit)
        total += 1
    for src,dst in [('| original | 2 | 4','| original | 2 | 8'),
                    ('| separate | 3 | 8 | yes','| separate | 3 | 8 | no'),
                    ('| 3 | 2 |','| 3 | 0 |'),('First paired','Omitted'),
                    ('copies yields 3','copies yields 2'),('No shading','Shading')]:
        assert src in text
        reject(text.replace(src,dst),p,g)
        total += 1
print('PASS three decision paths and',total,'mutated summaries and inputs')
