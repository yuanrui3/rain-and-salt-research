"""Rescore fixed predictions against the two archived common-block replays."""
from unittest.mock import patch
import numpy as np
import encoding_membership as em

M = em.M


def read():
    seen = []
    record = M.replay.record
    def monitor():
        events = record()
        seen.append(events)
        return events
    captured = {}
    def collect(labels,fields,ref,t,pred,enc,cond):
        if pred==enc:
            captured[pred,cond] = labels,fields,ref,t
    with patch.object(M.replay,'record',monitor):
        em.evaluate(collect)
    trace, = seen
    z,w = M.replay.fixture()
    M.replay.check(trace,(z,w))
    _,_,base,fine = trace[2][0]
    assert len(captured)==8
    for _,_,ref,_ in captured.values():
        np.testing.assert_array_equal(ref,np.tile(base,(1,2,1)))
    return captured,base,fine


def codes(q):
    data = M.S.packed(q)
    cov,f = data[...,0],data[...,2]
    gate,frost = M.replay.codes(q)
    np.testing.assert_array_equal(frost,f.ravel())
    np.testing.assert_allclose(gate,M.mask(cov).ravel(),rtol=0,atol=1e-14)
    t = np.clip(-q[...,0]/1.25,0,1)
    np.testing.assert_array_equal(cov,np.floor(.5+255*(3*t**2-2*t**3)))
    return cov,f,M.mask(cov)


def replay(check=None):
    captured,base,fine = read()
    a,b = codes(base),codes(fine)
    print('coverage frost gate changed',*(np.count_nonzero(x!=y) for x,y in zip(a,b,strict=True)))
    state = np.tile(fine,(1,2,1))
    for enc in em.ENC:
        target,_ = M.render(em.frost(state,enc),np.tile(b[0],(1,2)),'analytic')
        previous = captured[enc,em.membership.CONDITIONS[0]][3]
        changed = np.max(abs(target[:,:2]-previous[:,:2]),axis=(2,3))>1e-12
        print(enc,'changed histories',int(changed.sum()))
        before,after = [],[]
        for cond in em.membership.CONDITIONS:
            labels,fields,ref,t = captured[enc,cond]
            np.testing.assert_array_equal(previous,t)
            values = []
            for q,field in fields.values():
                core = em.joint.channel_scores(q,fine,field)
                distances = [em.prior.paired_error(field[...,c],target[...,c])[0]
                             for c in (slice(3,4),slice(0,3))]
                values.append(np.column_stack((core,*distances)))
            signs = em.prior.sign(values[1]-values[0])
            new = {key:''.join('LTH'[j+1] for j in row)
                   for key,row in zip(labels,signs,strict=True)}
            changes = [sum(new[k][j]!=labels[k][j] for k in labels) for j in range(6)]
            assert changes[0]==changes[2]==changes[3]==0
            oldset,newset = [{k for k,v in row.items() if v=='LLHHHH'} for row in (labels,new)]
            before.append(oldset)
            after.append(newset)
            print(enc,*cond,*changes,len(newset-oldset),len(oldset-newset))
            if check:
                check(enc,cond,labels,new,fields,state,target,ref,t)
        old,now = set.intersection(*before),set.intersection(*after)
        print(enc,'all',len(old),len(now),len(old&now),len(now-old))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    replay()
