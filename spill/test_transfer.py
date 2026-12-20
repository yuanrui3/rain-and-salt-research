"""Compare block transfers with a separate per-event two-pond ledger."""
from itertools import product
from storage import transfer


def explicit(a,b,x,y,row,actions):
    unmet = spill = lost = shortage = 0
    for i in range(len(row)+1):
        x += row[i-1] if i else 0
        if x > a:
            y += x-a
            spill += x-a
            x = a
        if x < 0:
            unmet -= x
            x = 0
        if y > b:
            lost += y-b
            y = b
        y += actions.get(i,0)
        if y > b:
            lost += y-b
            y = b
        if y < 0:
            shortage -= y
            y = 0
    return x,y,spill,unmet,lost,shortage


def check():
    n = 0
    for row in product((-3,0,4),repeat=4):
        for a,b,x,y in [(3,2,0,0),(3,5,3,2),(2,3,1,3)]:
            for i,j in product(range(5),repeat=2):
                actions = {i:-2,j:-1} if i!=j else {i:3}
                result = transfer(a,b,x,y,row,actions)
                assert result == explicit(a,b,x,y,row,actions)
                u,v,_,d,w,q = result
                assert u+v+w == x+y+sum(row)+sum(actions.values())+d+q
                n += 1
    return n


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print(check(),'action schedules and water ledgers verified')
