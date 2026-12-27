"""Cross-check signed identities and both sets of decisions."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import frost_shared as s


def controls():
    x,y,z,w = [(100,20,i) for i in range(4)]
    assert s.c.matches((x,y,x,y))==(True,True)
    assert s.c.matches((x,x,y,y))==(False,True)
    for v in ((x,x,x,y),(x,y,(100,21,0),y),(x,y,(101,20,0),y)):
        assert s.c.matches(v)==(False,False)
    a = x,x,y,z
    b = w,y,w,z
    assert s.classify(a,b)==1
    assert s.classify(a,(w,z,w,y))==2
    assert s.classify(a,(z,y,y,z))==3
    assert s.classify(a,((101,20,3),y,w,z))==3
    # Exhaust all four-cell sequences on three keys, with ordered multiplicity.
    vocab = list(product((x,y,z),repeat=4))
    for left,right in product(vocab,repeat=2):
        assert s.classify(left,right)==s.permute(left,right)
        assert s.c.matches(left)[1]==(not s.pattern(left))


def verify():
    controls()
    root = Path(__file__).parent
    out = StringIO()
    with redirect_stdout(out):
        s.c.replay()
        s.report()
    lines = out.getvalue().splitlines()
    assert len(lines)==20
    def row(paper,cells):
        assert paper.count('| '+' | '.join(cells)+' |')==1
    first = (root/'FrostCancel.md').read_text().splitlines()
    second = (root/'FrostShared.md').read_text().splitlines()
    counts = {}
    for i,line in enumerate(lines):
        cells = line.split()
        if cells[0]=='audit':
            assert all(float(v)==0 for v in cells[3 if i<14 else 2:])
        elif cells[0]=='extra':
            assert cells[2:]==['0','0']
        elif i<14:
            bits,rule,group,low,high,agree,fail,unknown,lost,reverse,num = cells
            assert lost==reverse=='0'
            assert int(agree)+int(fail)+int(unknown)==(164 if group=='all' else 71)
            assert rule in s.c.RULES
            row(first,[bits,group.title(),low,high,agree,fail,unknown,'—' if num=='-' else num])
            counts[bits,group,rule] = cells[3:]
        else:
            bits,group,*rest = cells
            n = 164 if group=='all' else 24
            assert sum(map(int,rest[:4]))==sum(map(int,rest[4:7]))==n
            row(second,[bits,group.title(),*rest[:-1],'—' if rest[-1]=='-' else rest[-1]])
    assert len(counts)==8
    for bits,group in product(('8','16'),('all','subset')):
        assert counts[bits,group,'history']==counts[bits,group,'multiset']
    print(out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
