"""Second panel search via explicit integer labels, without pair masks."""
from pathlib import Path
from panel import tables,evaluate


def direct(rows,h):
    # Each edge index stays within the table for every allowed shift.
    columns=[]
    for row in rows:
        ids={}
        observed=[]
        for j in range(111,144):
            seq=tuple(row[j+z+1]-row[j+z] for z in range(-h,h+1))
            observed.append(ids.setdefault(seq,len(ids)))
        columns.append(observed)
    total=len(set(zip(*columns)))
    # Six bits hold each of the at most 33 observed labels.
    def scan(start,width,labels,chosen):
        if width==0:
            if len(set(labels))==total:
                yield chosen
            return
        for i in range(start,17-width):
            ext=[(q<<6)+r for q,r in zip(labels,columns[i])]
            yield from scan(i+1,width-1,ext,chosen+(i,))
    for width in range(17):
        best=list(scan(0,width,[0]*33,()))
        if best:
            return h,total,width,len(best),min(best)


def validate(root):
    lines=[]
    for mode,bits,_,rows in tables(root):
        first,summary=evaluate(rows)
        expected=[direct(rows,h) for h in (0,1,4,5,16)]
        assert expected==summary
        # Refinement is monotone. The first full partition here is
        # either already found by h=1, or absent even at h=16.
        assert first==next((r[0] for r in expected if r[1]==33),None)
        if mode=='base':
            assert first is None and all(r[2:]==(1,16,(0,)) for r in summary)
        if mode=='neural' and bits==8:
            assert expected[0][1:4]==(33,7,15)
        for h,total,k,n,indices in expected:
            lines.append(f'| {mode} | {bits} | {h} | {total} | {k} | {n} | '+', '.join(map(str,indices))+' |')
        print(mode,bits,first,expected)
    doc=Path(__file__).with_name('Panel.md').read_text()
    assert lines==[s for s in doc.splitlines() if s.startswith(('| neural','| analytic','| base'))]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
