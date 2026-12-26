"""Full map separation using the response to a final one-sided action."""


def partition(keys):
    ids = {}
    return tuple(ids.setdefault(key,len(ids)) for key in keys)


def depths(table):
    if len(table)<2:
        raise ValueError('Expected at least two state observations')
    n = len(table)-1
    labels = partition([table[i+1]-table[i] for i in range(n)]+[0])
    for h in range(n):
        yield labels
        if len(set(labels))==n+1:
            return
        updated = partition((v,labels[max(0,i-1)],labels[min(n,i+1)])
                            for i,v in enumerate(labels))
        if updated==labels:
            assert len(set(table))==1
            return
        labels = updated
    raise AssertionError('Exceeded the state separation bound')


def first_full(table):
    for h,labels in enumerate(depths(table)):
        if len(set(labels))==len(table):
            return h
    return None
