"""Trace descriptive claims, examples and independent counts to their records."""
from pathlib import Path

from audit_datum import verify, members
from datum import BITS, summary
from datum_reference import connected
from audit_gate import independent

HERE = Path(__file__).resolve().parent


def claims(doc,paper,lines,result):
    zones,always,_,each,_,_ = result
    levels = [z for z,_ in independent().values()]
    prefix = [levels[i] for i in sorted(members(always))]
    assert prefix==[[2,4,2,0,0,0],[3,0,2,0,0,0],[3,4,2,0,0,0]]
    for z in prefix:
        assert '('+','.join(map(str,z))+')' in doc
    assert each==[always if i in (9,13) else 0 for i in range(16)]
    assert [q for q,b in BITS.items() if zones['all'][2]&b]==[(0,1)]
    assert [q for q,b in BITS.items() if zones['all'][4]&b]==[
        (1,3),((1,0),(2,0)),((1,1),(2,0)),((1,1),(2,1)),((1,2),(2,1)),((1,2),(2,2))]
    tables = [s for s in doc.splitlines() if s.startswith(('| All |','| Positive spill |','| Zero spill |'))]
    assert len(tables)==6
    for i,label in enumerate(('All','Positive spill','Zero spill')):
        n,lo,u,hi,v,a,b,c,x,y,z = map(int,lines[1+i].split()[1:])
        p,q,r,s,t,w = map(int,lines[5+i].split()[1:])
        for j,values in enumerate(((n,lo,hi,a,b,c,p,q,r),(x,y,z,s,t,w))):
            assert tables[i+3*j]=='| '+label+' | '+''.join(f'{num:,} | ' for num in values).rstrip()
        if i==0:
            assert f'are {u} and {v}' in doc
            assert f'in {p} of {n} histories. Requiring positive depth gave {q}.' in paper
            assert a==3 and 'Just three histories retained an effect' in paper
    # Descriptive example in the text, separate from the extremal masks.
    example = [0,0,3,0,0,2]
    assert example in levels
    for strict in (False,True):
        values = []
        for first in (1,4):
            m = 0
            for tick,z in enumerate(example,1):
                m = 1 if connected(z,tick>=first,0,strict)&(1<<8) else m/2
            values.append(m)
        assert values==([1/8,0] if strict else [1,1])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    doc = (HERE/'DatumResults.md').read_text()
    paper = (HERE.parent/'PAPER.md').read_text()
    lines = (HERE/'datum.txt').read_text().splitlines()
    result = summary()
    claims(doc,paper,lines,result)
    for token in ('5,394','2 and 2031744','(3,0,2,0,0,0)','positive depth gave 59'):
        try:
            claims(doc.replace(token,'?'),paper.replace(token,'?'),lines,result)
        except AssertionError:
            continue
        raise AssertionError('missed text change '+token)
    for i in (1,2,3,5,6,7):
        changed = lines.copy()
        changed[i] += ' 1'
        try:
            verify(result,changed)
        except AssertionError:
            continue
        raise AssertionError('invalid row accepted')
    print('Checked both tables, witnesses, pulse examples and ten corrupted records or claims')
