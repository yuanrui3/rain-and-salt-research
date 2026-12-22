"""Two scalar roughness responses, one site per history."""
def check(a,b):
    loss = lambda x: max(map(abs,x))
    budget = loss([u-v for u,v in zip(a,b)])
    assert abs(loss(a)-loss(b)) <= budget
    return loss(a),loss(b),budget


assert check((.5,0),(0,.75)) == (.5,.75,.75)
assert check((.5,-.25),(.5,-.25)) == (.5,.5,0)
u,v,b = check((.5,0),(.25,0))
x,y,c = check((0,.25),(0,.5))
assert u>x and v<y and u-x-b-c == v-y
print('PASS history switch, identity and reversal')
