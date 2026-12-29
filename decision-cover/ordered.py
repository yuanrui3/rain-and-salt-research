"""Decision table size on finite ordered states, checked by exact enumeration."""
from fractions import Fraction as F
from itertools import combinations_with_replacement,product
assert __debug__

def greedy(rows,e,physical):
    if not rows or not rows[0] or e<0 or any(len(x)!=len(rows[0]) for x in rows):
        raise ValueError('incomplete matrix')
    if any(a>b for x,y in zip(rows,rows[1:]) for a,b in zip(x,y)):
        raise ValueError('unordered gains')
    def ok(left,right):
        first,last=rows[left],rows[right]
        if not physical:return all(a>=-e or b<=e for a,b in zip(first,last))
        return any(all(a>=-e if t>0 else b<=e for t,a,b in zip(row,first,last)) for row in rows)
    i=n=0
    while i<len(rows):
        end=i
        while end+1<len(rows) and ok(i,end+1):end+=1
        n+=1
        i=end+1
    return n

def exhaustive(rows,e,physical):
    options=([tuple(int(v>0) for v in row) for row in rows] if physical
             else list(product((0,1),repeat=len(rows[0]))))
    for count in range(1,len(rows)+1):
        for book in combinations_with_replacement(options,count):
            if all(any(all(max(v,0)-a*v<=e for a,v in zip(action,row))
                       for action in book) for row in rows):
                return count
    raise AssertionError('no code')

def test():
    columns=list(combinations_with_replacement(range(-2,3),3))
    pairs=0
    for col1,col2,e in product(columns,columns,range(3)):
        rows=list(zip(col1,col2))
        sizes=[]
        for rule in (False,True):
            n=greedy(rows,e,rule)
            assert n==exhaustive(rows,e,rule)
            sizes.append(n)
        assert sizes[0]<=sizes[1] and (e or sizes[0]==sizes[1])
        pairs+=1
    assert pairs==3675
    print('matched',pairs,'matrix-budget pairs in both models')
    bad=[(2,),(-2,),(2,)]
    assert exhaustive(bad,0,False)==2
    try:greedy(bad,0,False)
    except ValueError:pass
    else:raise AssertionError('unordered input accepted')
    for u in ((0,1),(0,F(1,2),1)):
        gains=[tuple(F(a+b*x,6)-1 for a,b,c in ((1,7,4),(4,7,1))) for x in u]
        print(gains)
        expected=([(2,2),(2,2),(1,2),(1,2),(1,1)] if len(u)==2
                  else [(3,3),(2,2),(1,1),(1,1),(1,1)])
        for e,pair in zip((F(0),F(13,40),F(1,3),F(33,40),F(5,6)),expected):
            vals=[greedy(gains,e,p) for p in (False,True)]
            assert vals==[exhaustive(gains,e,p) for p in (False,True)]
            assert tuple(vals)==pair
            print(e,vals)
if __name__=='__main__':test()
