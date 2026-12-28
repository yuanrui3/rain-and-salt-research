"""Classify late dry-first links by equality of the coarse outputs."""
from collections import Counter
from math import comb
from weather_join_late import HERE,sha256,data,build,masks,np
from schedule_oracle import replay

PLAN='3c6e66d0fc8890b00bea177b0a2e8512a3038b3f130ecec2ff322a89ab22ee77'

def analyze():
    assert __debug__ and sha256((HERE/'WeatherJoinBlindPlan.md').read_bytes()).hexdigest()==PLAN
    records=data()
    ref=next(ref for name,q,ref,fine in replay.record()[2] if name=='coarse')
    gate=replay.SURFACE.smooth((replay.SURFACE.packed(ref)[:,1,0]/255-.04)/.90)
    assert gate.shape==(164,)
    rows=(HERE/'weather-join-late.txt').read_text().splitlines()[1:]
    results=[]
    for source in ['residual','raw']:
        late={m:(f-t if source=='residual' else f)[:,3] for m,(f,t) in records.items()}
        classes=[Counter(map(tuple,v)) for v in late['coarse']]
        links=np.array([[[tuple(i)==tuple(j) for j in v] for i in v] for v in late['coarse']])
        total=sum(comb(n,2) for c in classes for n in c.values())
        tables=build(records,source)
        assert np.array_equal(links,masks(tables,'rough')[2])
        for field in ('normal','rough'):
            line,=[r.split() for r in rows if r.startswith(f'{source} {field} combined ')]
            assert int(line[10])==total and int(line[3])==2*total
        for (zero,n),count in sorted(Counter((bool(g==0),len(c)) for g,c in zip(gate,classes,strict=True)).items()):
            print(source,'zero_gate',int(zero),'distinct',n,'storms',count)
        print(source,'swaps',total)
        for m in ('main','both'):
            v=late[m]
            changed=np.argwhere(links & np.any(v[:,:,None]!=v[:,None,:],axis=-1))
            print(source,m,'changed_links',len(changed),'first',changed[0].tolist() if len(changed) else '-')
        results.append(links)
    print('disagreeing_links',np.count_nonzero(results[0]!=results[1]))
    return results

if __name__=='__main__':
    analyze()
