"""Recompute decisions from printed coefficients with decimal arithmetic."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

from reliability import HEADER,QUESTION,CASES,METRICS,BASES

EPS = D('1e-10')
GRID = [D(i)/1024 for i in range(513)]


def count(bits):
    return (str(bits.index(True)) if any(bits) else 'none',str(sum(bits)))


def read(text):
    lines = iter(text.splitlines())
    assert next(lines)==HEADER
    result,decision = {},{}
    for t,metric,base in product(('2','10'),METRICS,BASES):
        key = t,base,metric
        flags,points,losses,certs = {},[],[],[]
        for case in CASES:
            row = next(lines).split()
            assert row[:4]==[*key,case] and len(row)==14
            a,b,c,cmp,tenth = map(D,row[4:9])
            if case!='exclusive':
                assert cmp==target and a==initial
            else:
                target,initial = cmp,a
            assert c==0 or case=='independent'
            f = lambda p:a+p*(b+c*p)
            assert abs(f(D('.1'))-tenth)<D('1e-14')
            values = [f(p) for p in GRID]
            d = [v-cmp for v in values]
            ok = [v < -EPS for v in d]
            flags[case] = [int(v>EPS)-int(v< -EPS) for v in d]
            assert row[9]==count([not bit for bit in ok])[0]
            assert int(row[10])==sum(x!=y for x,y in zip(ok,ok[1:]))
            assert int(row[11])==sum(abs(v)<=EPS for v in d)
            assert abs(min(abs(abs(v)-EPS) for v in d)-D(row[12]))<D('1e-14')
            assert row[13] in ('agree','unresolved')
            certs.append(row[13])
            points.append(row[9])
            losses.append(tenth)
        assert len(set(certs))==1
        if metric in ('endpoint','action'):
            assert len(set(points))==1 and max(losses)-min(losses)<EPS
        first = [x<0<=y for x,y in zip(flags['independent'],flags['largest'])]
        opposite = [x*y==-1 for x,y in zip(flags['exclusive'],flags['shared'])]
        decision[key] = (*count(first),*count(opposite),certs[0])
        result[key] = initial,target,points,losses,certs[0]
    assert next(lines)==QUESTION
    for k,data in decision.items():
        assert next(lines).split()==[*k,*data]
    assert next(lines)=='sign_changes 00 10 01 11 adaptive uniform'
    for t in ('2','10'):
        tag,*raw = next(lines).split()
        changes = list(map(int,raw))
        assert tag==t and len(changes)==6 and all(0<=v<=512 for v in changes)
        for j,name in enumerate(BASES):
            if sum(changes[:4])+changes[4+j]:
                assert decision[t,name,'sign'][-1]=='unresolved'
    assert next(lines,None) is None
    return result,decision


def tables(result,decision):
    for key,(start,base,points,_,status) in result.items():
        t,name,metric = key
        if metric=='interaction' or (t,name)==('2','adaptive'):
            assert status==decision[key][-1]
            yield '| '+' | '.join([*key,f'{start:.6f}',f'{base:.6f}',*points,
                                   ])+' |'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    root = Path(__file__).resolve().parent
    data = read((root/'results.txt').read_text('ascii'))
    document = (root/'Results.md').read_text('utf8')
    assert list(tables(*data))==[s for s in document.splitlines() if s.startswith(('| 2 |','| 10 |'))]
    print('PASS decimal reconstruction of 120 curves, 24 decisions and the displayed table')
