"""Exhaustively compare compositions with canonical dose sweeps."""
from itertools import product
from marked_dose import size,descriptors,query,recover
from test_marked import closure
from test_marked_both import graph


def main():
    witness = None
    for n in range(8):
        single,_ = closure(n,1)
        all_rows = set()
        doses = range(-n,n+1)
        for p,s in product(single,repeat=2):
            rows = tuple(tuple(s[min(n,max(0,y+d))] for d in doses) for y in p)
            all_rows.add(rows)
        assert len(all_rows)==size(n)
        predicted = set()
        for desc in descriptors(n):
            rows = tuple(tuple(query(desc,x,d) for d in doses) for x in range(n+1))
            assert recover(n,rows)==desc and rows not in predicted
            predicted.add(rows)
        assert predicted==all_rows
        triples = {}
        for rows in sorted(predicted):
            assert tuple(tuple(n-y for y in r[::-1]) for r in rows[::-1]) in predicted
            if n:
                key = tuple(tuple(r[n+d] for r in rows) for d in (-1,0,1))
                if witness is None and key in triples:
                    witness = n,triples[key],rows
                triples[key] = rows
        if n:
            assert triples.keys()==graph(n)
    assert witness
    print('first',*witness)


if __name__=='__main__':
    main()
