"""Test a label rank against all small histories and registered tables."""
from itertools import product
from random import Random
from test_marked import closure
from test_marked_sequence_codec import direct
from marked_material import labels,words,count
from label_index import Directory,query


def invalid(book):
    for rank in (-1,book.size,True):
        try:
            book.unpack(rank)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid index')


def small(n):
    single,_ = closure(n,1)
    ramps = {f:(f.index(f[0]+1)-1 if f[-1]!=f[0] else 0,f[-1]-f[0],f[0]) for f in single}
    cases = [((r,),f) for f,r in ramps.items()]
    for k in range(3):
        if k:
            cases = [((*history,r),tuple(f[max(0,min(n,x+d))] for x in row for d in range(-n,n+1)))
                     for history,row in cases for f,r in ramps.items()]
        questions = list(product(range(n+1),product(range(-n,n+1),repeat=k)))
        for z in set(product(range(3),repeat=n+1))|{tuple(range(n+1))}:
            book = Directory(z,k)
            invalid(book)
            assert book.size==count(n,k,words(z))
            expected = {}
            translated = {}
            for history,row in cases:
                if row not in translated:
                    translated[row] = bytes(z[i] for i in row)
                target = translated[row]
                rank = book.rank(history)
                assert expected.setdefault(target,rank)==rank
            assert sorted(expected.values())==list(range(book.size))
            for target,rank in expected.items():
                rec = book.unpack(rank)
                assert book.rank(rec)==rank
                assert bytes(z[query(rec,x,ds)] for x,ds in questions)==target
        print('small',n,k,len(cases),len(translated),flush=True)


def large(mode,seed,rng):
    codes = labels(mode,seed)
    for name,sl in [('rough',slice(3,4)),('normal',slice(0,3)),('joint',slice(0,4))]:
        fields = []
        for site in (0,110,169,220):
            z = [tuple(x) for x in codes[site,:,sl]]
            stats = words(z)
            for k in (0,1,8,64):
                book = Directory(z,k)
                assert book.size==count(255,k,stats)
                invalid(book)
                arrays = [book.text,book.first,book.edges,book.prefix,book.suffixes,book.low,book.offsets]
                length = sum(map(len,arrays))
                assert length==256+stats[0]+5*len(book.edges)+2
                fields.append(length)
                cases = []
                for rank in [0,book.size-1]+[rng.randrange(book.size) for _ in range(16)]:
                    hist = book.unpack(rank)
                    assert book.rank(hist)==rank
                    cases.append(hist)
                for _ in range(16):
                    hist = []
                    for j in range(k+1):
                        w = rng.randrange(256)
                        hist.append((rng.randrange(256-w),w,rng.randrange(256-w)))
                    cases.append(hist)
                for hist in cases:
                    rec = book.unpack(book.rank(hist))
                    questions = [(0,[-255]*k),(255,[255]*k),(127,[0]*k)]
                    questions.extend((rng.randrange(256),[rng.randint(-255,255) for _ in range(k)]) for _ in range(4))
                    for x,ds in questions:
                        assert z[direct(255,hist,x,ds)]==z[query(rec,x,ds)]
        print('fields',mode,seed,name,min(fields),max(fields),flush=True)


if __name__=='__main__':
    for n in range(4):
        small(n)
    rng = Random(271231)
    for mode,seed in product(('neural','reference'),(142,251)):
        large(mode,seed,rng)
