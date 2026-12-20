"""Check every published accounting identity on the serialized rows."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

EPS = D('1e-14')


def close(x,y):
    assert abs(x-y)<=EPS


def sign(x):
    return '+' if x>EPS else '-' if x<-EPS else '0'


def audit(text):
    terms,answers = {},{}
    for row in text.splitlines()[1:]:
        if row.startswith('decision mask '):
            continue
        if row.startswith('decision '):
            _,mask,path,subset,*labels = row.split()
            key = mask,path,subset
            assert key not in answers
            answers[key] = labels
        else:
            mask,path,subset,arm,*values = row.split()
            key = mask,path,subset,arm
            assert key not in terms and len(values)==4
            c,s,b,d = terms[key] = list(map(D,values))
            close(c+s+b,d)
            if arm!='difference':
                assert min(c,s,d)>=0 and abs(b)<=2*(c*s).sqrt()+EPS
    assert len(terms)==36 and len(answers)==12
    for mask,path in product(('open','gated'),('segment','axes')):
        for arm in ('main','both','difference'):
            full,rest,one = [terms[mask,path,label,arm] for label in ('all','omit30','only30')]
            for x,y,z in zip(full,rest,one):
                close(x,(163*y+z)/164)
        for label in ('all','omit30','only30'):
            key = mask,path,label
            lo,hi,diff = [terms[key+(arm,)] for arm in ('main','both','difference')]
            for a,b,delta in zip(lo,hi,diff):
                close(b-a,delta)
            close(diff[3],terms[mask,'segment',label,'difference'][3])
            signs = list(map(sign,diff))
            verdict = 'no_increase'
            if signs[-1]=='+':
                verdict = 'no' if signs[0]=='+' else 'yes'
            assert answers[key]==signs+[verdict]


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report = Path(__file__).with_name('results.txt').read_text(encoding='ascii')
    audit(report)
    print('PASS 36 accounting rows and 12 decisions')
