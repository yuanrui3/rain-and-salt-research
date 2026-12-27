"""One shared path of known unit moves through a registered patch."""
from itertools import combinations
from pathlib import Path
from panel_fault import tables,best


def route(a,b):
    # Visit both extremes, nearer first.
    return (-1,)*a+(1,)*(a+b) if a<=b else (1,)*b+(-1,)*(a+b)


def optimize(rows):
    answers={}
    # Each site mask says which sites can distinguish a pair on the path.
    edges=list(combinations(range(111,144),2))
    single={}
    for z in range(-16,17):
        delta=[[r[i+1+z]-r[i+z] for i in range(111,144)] for r in rows]
        single[z]=[sum(1<<k for k,row in enumerate(delta) if row[x-111]!=row[y-111]) for x,y in edges]
    candidates=sorted((len(route(a,b)),a,b) for a in range(17) for b in range(17) if len(route(a,b))<=16)
    for ticks,a,b in candidates:
        masks=[0]*len(edges)
        for z in range(-a,b+1):
            masks=[x|y for x,y in zip(masks,single[z])]
        # Include a zero mask if even all sites fail.
        for d in (1,2,3):
            if (d,d) in answers:
                continue
            result=best(set(masks),d)
            if result:
                for k in range(result[0],17):
                    answers.setdefault((d,k),(ticks,a,b,result[2]))
    return answers


if __name__=='__main__':
    mode,bits,_,rows=next(tables(Path(__file__).resolve().parents[1]))
    assert (mode,bits)==('neural',8)
    print(optimize(rows))
