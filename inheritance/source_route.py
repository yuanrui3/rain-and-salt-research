"""Audit selection and scalar call routing against unfiltered training inputs."""
import sys
import numpy as np
import study
from trace_check import matched,scalar_boundaries
from replay_paths import collect

sys.path.insert(0,str(study.ROOT))
from shelter import check as surface
from transition import rollout
from integration.audit import propagate


def provenance(raw,chosen):
    start,events = raw
    x,b,probes = chosen
    rows = []
    groups = {n:[] for n in range(3,8)}
    for a in range(0,1024,2):
        s = events[a,3,2]
        assert s==events[a+1,3,2] and s%480==0
        if 3<=s//480<=7:
            groups[int(s//480)].append(len(rows))
            rows.extend((a,a+1))
    assert list(map(len,groups.values()))==[38,33,43,25,25]
    expected = [i+j for g in groups.values() for i in (g[0],g[-1]) for j in (0,1)]
    if probes!=expected:
        raise ValueError('wrong probe order')
    if not np.array_equal(x,start[rows]):
        raise ValueError('wrong initial states')
    if not np.array_equal(b,events[rows,:4]):
        raise ValueError('wrong weather')
    return rows


def controls(raw,chosen):
    x,b,probes = chosen
    other = b.copy()
    i,j = probes[0],probes[2]
    other[[i,i+1,j,j+1]] = b[[j,j+1,i,i+1]]
    misplaced = probes.copy()
    misplaced[0],misplaced[4] = probes[4],probes[0]
    results = []
    for events,ids,expected in [(raw[1][:len(x),:4],probes,'wrong weather'),
                               (other,probes,'wrong weather'),(b,misplaced,'wrong probe order')]:
        try:
            matched(x,events)
        except ValueError:
            results.append(False)
        else:
            results.append(True)
        try:
            provenance(raw,(x,events,ids))
        except ValueError as exc:
            assert str(exc)==expected
        else:
            raise AssertionError('missed source mismatch')
    return results


def audit():
    raw = rollout.generate('train')
    chosen = study.select(*(a.copy() for a in raw))
    x,b,probes = chosen
    rows = provenance(raw,chosen)
    print('filtered',*probes)
    print('source',*(rows[i] for i in probes))
    print('structural acceptance',*controls(raw,chosen))
    _,_,records,starts,_,_ = collect(surface,rollout.advance,x,b,2,3600)
    # Enumerate expected source inputs without using the recorded forcing.
    def calls():
        for i,src in enumerate(rows):
            events = raw[1][src]
            for j in range(4):
                yield i,('FF','target'),j,events[j]
            block = events[3]
            for timing in ('early','late'):
                first = 480 if timing=='early' else block[2]-480
                for step,seconds in enumerate((first,block[2]-first),3):
                    cut = block.copy()
                    cut[2] = seconds
                    yield i,('CF',timing),step,cut
    pending = iter(calls())
    errors = {'FF':[],'CF':[]}
    last = None
    def observe(z,e,site):
        nonlocal last
        i,key,j,event = next(pending)
        path = key[0]
        expected = raw[0][rows[i]] if j==0 else starts['C'][i] if path=='CF' and j==3 else last
        assert np.array_equal(z,expected) and site==event[1],(i,key,j)
        assert np.array_equal(e,[event[0],*event[2:]]),(i,key,j)
        last = propagate(z,e,site)
        diff = np.max(abs(records[key].steps[j][3][i]-last))
        assert diff<=1e-10,(i,key,j,diff)
        errors[path].append(diff)
        return last
    total = scalar_boundaries(observe,x,b,records,list(range(len(x))))
    assert total==2624 and next(pending,None) is None
    for path,values in errors.items():
        assert len(values)==1312
        print(path,len(values),max(values))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
