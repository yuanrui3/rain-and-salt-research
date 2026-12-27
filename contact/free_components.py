"""Prune a prefix only if even full channels elsewhere fail."""
from itertools import combinations
import numpy as np
import sparse_normals as sn

ONE = (1,2,4,8)
TWO = (3,5,6,9,10,12)
TEN = ((0,1,2,3,4,5,13,15),(9,8,8,8,10,8,8,8))


def pack(bits):
    return int.from_bytes(np.packbits(bits,bitorder='little'),'little')


def prepare():
    panels,codes,pairs,_,_,rivals = sn.inputs()
    diff = np.stack([codes[a]!=codes[b] for a,b in pairs])@np.array([1,2,4,8])
    planes = {}
    for i in range(16):
        for mask in ONE+TWO+(15,):
            selected = diff[:,:,i]&mask
            planes[i,mask] = tuple(pack(np.concatenate([selected[:,j+t] for j in range(3)])!=0)
                                   for t in range(3))
    return panels,planes,(pack(rivals),(1<<len(rivals))-1)


def failures(planes,sites,masks,relevant):
    for t in range(3):
        one = two = 0
        for i,m in zip(sites,masks,strict=True):
            current = planes[i,m][t]
            two |= one&current
            one |= current
        relevant &= ~two
    return relevant


def search(check=None):
    panels,planes,tasks = prepare()
    assert not failures(planes,*TEN,tasks[1])
    totals = {}
    for k,required in enumerate(tasks):
        for cost in (8,9):
            valid = set()
            covered = 0
            def visit(sites,prefix):
                nonlocal covered
                left = 8-len(prefix)
                need = cost-sum(m.bit_count() for m in prefix)-left
                ways = 4**left if not need else 6*left*4**(left-1)
                assert need in (0,1) and ways>0
                top = prefix+(15,)*left
                fail = failures(planes,sites,top,required)
                if fail or not left:
                    if check:
                        check(k,cost,sites,prefix,fail.bit_length()-1)
                    covered += ways
                    if not fail:
                        valid.add((sites,prefix))
                    return
                if left>need:
                    for choice in ONE:
                        visit(sites,prefix+(choice,))
                if need:
                    for choice in TWO:
                        visit(sites,prefix+(choice,))
            for sites in panels:
                visit(sites,())
            assert covered==144*(4**8 if cost==8 else 8*6*4**7)
            totals[k,cost] = valid
            print(('shift','joint')[k],cost,covered,len(valid),len({s for s,_ in valid}),
                  min(valid,default=None))
    return totals


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
