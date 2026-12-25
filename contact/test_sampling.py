from sampling import estimates


def observe(states,stride=1,phase=0):
    return estimates((i,states[i]=='L',states[i]=='C')
                     for i in range(phase,len(states),stride))


assert observe('CLULUCCC')==(2,5,5,True)
assert observe('CLCCCULCCC')==(2,2,7,True)
assert observe('CLUCC')==(2,3,None,False)
assert observe('CLCCCC',2)==(None,None,None,False)
assert observe('CCCC')==(None,None,None,False)
assert observe('LLL')==(None,None,None,False)
assert observe('LULCCC',2)==(4,4,None,False)
assert observe('LULCCC',2,1)==(None,None,None,False)
print('PASS rebound, delayed clearance, missed loading and short follow-up')
