"""Count padded state updates under three fixed grouping rules."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
import frozen_product as fp


def batches():
    rows = []
    def record(start,event,end,short,cost):
        duration = event[:,2]
        base = np.ceil(duration/1800).astype(int)
        for order in (0,1):
            idx = slice(order,None,2)
            rows.append((duration[idx],base[idx],cost[idx],start[idx],event[idx]))
    with redirect_stdout(StringIO()):
        fp.run(record)
    assert len(rows)==20 and all(len(row[0])==164 for row in rows)
    assert [sum(int(row[k].sum()) for row in rows) for k in (1,2)]==[7712,5722]
    assert [sum(int(row[k].max())*164 for row in rows) for k in (1,2)]==[11808]*2
    return rows


def price(cost,width,key):
    index = np.arange(len(cost)) if key is None else np.argsort(-key,kind='stable')
    ordered = cost[index]
    restored = np.empty_like(cost)
    restored[index] = ordered
    assert np.array_equal(restored,cost)
    full = np.pad(ordered,(0,-len(cost)%width))
    return int(full.reshape(-1,width).max(axis=1).sum())*width


def compute(rows):
    result = {}
    for w in (32,8,16,64):
        for scheme in ('input','duration','updates'):
            totals = []
            for k in (1,2):
                total = 0
                for row in rows:
                    cost = row[k]
                    key = dict(input=None,duration=row[0],updates=cost)[scheme]
                    paid = price(cost,w,key)
                    lower = sum(w*((int((cost>=j).sum())+w-1)//w)
                                for j in range(1,int(cost.max())+1))
                    assert paid>=lower
                    if scheme=='updates' or (k==1 and scheme=='duration'):
                        assert paid==lower
                    total += paid
                totals.append(total)
            result[w,scheme] = tuple(totals)
    return result


def report(result):
    for (w,scheme),(base,product) in result.items():
        if scheme=='updates':
            assert base==result[w,'duration'][0]
        print(w,scheme,base,product,base-product,f'{(base-product)/3280:.4f}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report(compute(batches()))
