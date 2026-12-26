"""Assemble the common display grid without consulting shading errors."""
from fractions import Fraction
from endpoint_bytes import M,CAP,encode,decode,save,restore
from split import construct
from audit_split import audit
from boundary_check import check_branch


def build(branches):
    events = []
    for branch,(cuts,steps,rows) in sorted(branches.items()):
        for (lo,hi),step in zip(cuts,steps,strict=True):
            events.append((lo,hi,[(branch,k) for k,a,b in step]))
    events.sort()
    last = 0
    keys,ranks = [],[]
    for lo,hi,changes in events:
        q = int(lo*M)
        if not last<lo<=hi<1 or not q<lo*M<=hi*M<q+1:
            raise ArithmeticError('Uncertified cut order or grid relation')
        keys.append(changes)
        ranks.append(q)
        last = hi
    points,proof = construct(keys,ranks,M)
    audit(keys,ranks,M,points,proof)
    if points is None:
        return 'collision',proof
    if len(points)+1>CAP:
        return 'capacity',len(points)+1
    raw = encode(points)
    splits = decode(raw)
    assert list(splits)==points and len(raw)==4*len(proof)
    assert save(splits,Fraction(0))==bytes(2)
    for i,(q,r) in enumerate(zip([0,*splits],[*splits,M],strict=True)):
        x,y = Fraction(q,M),Fraction(r,M)
        record = i.to_bytes(2,'little')
        assert save(splits,y)==record and restore(splits,record)==(x,y)
        assert save(splits,(x+y)/2)==record
    peaks = {b:check_branch(splits,*data) for b,data in sorted(branches.items())}
    return 'fits',(len(points)+1,len(raw),peaks)
