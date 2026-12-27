"""Independent first-use identities, direct lookup and archive controls."""
from itertools import permutations
from origin_cache import ARCHIVE,REQUESTS,MODES,select,visit,allowed
from evidence import Case,check_transfer


def check():
    direct=dict(zip(REQUESTS,(0,1,2,0,2,1),strict=True))
    assert list(visit(REQUESTS,'neither').values())==[0,1,0,0,0,1]
    for records in permutations(ARCHIVE):
        assert all(select(records,h,t)==v for (h,t,a),v in direct.items())
        assert select(records,'C',3)==2 and select(records,'C',5)==3
    assert not allowed(ARCHIVE[0],3) and allowed(ARCHIVE[0],4)
    assert allowed(ARCHIVE[2],4)
    for records in (ARCHIVE+((5,'C',3,3,6),),ARCHIVE[3:]):
        try:
            select(records,'C',4)
        except ValueError:
            continue
        raise AssertionError('invalid lookup accepted')
    for order in permutations(REQUESTS):
        for mode in MODES:
            got=visit(order,mode)
            for q in order:
                if q[0]=='D' or mode in ('both','origin'):
                    expected=direct[q]
                else:
                    first=next(r for r in order if r[0]=='C' and (mode=='neither' or r[2]==q[2]))
                    expected=direct[first]
                assert got[q]==expected
    groups=[Case(str(j),p,h,str(j),str(j+10),str(j+20))
            for j,(p,h) in enumerate(zip(('train','development','test','test'),'ABCD'),1)]
    assert check_transfer(groups)==4
    groups[-1]=Case('4','test','D','4','12','24')
    try:
        check_transfer(groups)
    except ValueError as exc:
        assert str(exc)=='split event_family'
    else:
        raise AssertionError('shared family passed')


if __name__=='__main__':
    check()
    print('PASS forecast identity, availability and partition controls')
