"""Independent full searches over manufactured timestamps and replay controls."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from grid_audit import summarize
from test_windows import fixture,run,MS,S,reject
from windows import Point,Gap
from verify_resample import expected


def regular():
    for d in (0,5,25,55):
        segment=object()
        trace=[Point(t,t+d*MS,0,(),i,t,segment) for i in range(81) for t in [S+i*50*MS]]
        for p in range(10):
            result=summarize(trace,S+(500+p)*MS,10*MS,300)
            assert result['coverage']==dict(scheduled=300,outside=0,invalid=0,
                                            break_between=0,supported=300,no_available=0)
            assert len(result['methods'])==5
            for rule,v in result['methods'].items():
                row=expected(d,p,rule)
                assert (v['rows'],v['unavailable'],v['future_capture'],v['frames'])==row[3:7]
                residues=range(p,50,10)
                if rule=='available':
                    wait=0
                elif rule=='floor':
                    wait=max(0,d-p)
                elif rule=='nearest':
                    wait=max(d-r+50*(r>25) for r in residues)
                else:
                    wait=max(d+(-r)%50 for r in residues)
                assert v['max_wait_ns']==wait*MS


def irregular(mutate=False):
    def shift(i,kind,r):
        if i==3 and kind=='wide':
            return None
        delta=(0,0,10,10,10,0,0,0)[i]*MS
        if kind=='model':
            return replace(r,eof=r.eof+delta,logged=r.eof+delta+25*MS,big=i>=6,
                           lanes=(0,1,1,0) if mutate else r.lanes)
        return replace(r,sof=r.sof+delta,eof=r.eof+delta,logged=r.logged+delta)
    return run(fixture(last=7,transform=shift))[1]


def check():
    regular()
    trace=irregular()
    assert [x.capture//MS-3000 for x in trace]==[0,50,110,160,210,250,300,350]
    assert [i for i,x in enumerate(trace) if type(x) is Gap]==[3]
    args=(3*S-5*MS,5*MS,73)
    result=summarize(trace,*args)
    assert summarize(irregular(True),*args)==result
    # Enumerate within three predetermined continuous ranges, inclusive of endpoints.
    runs=((0,50,110),(210,250),(300,350))
    entries={k:[] for k in ('available','floor','nearest','linear','held_linear')}
    for t in range(-5,356,5):
        for run_times in runs:
            if not min(run_times)<=t<=max(run_times):
                continue
            before=[x for x in run_times if x+25<=t]
            if before:
                entries['available'].append((t,[max(before)]))
            entries['floor'].append((t,[max(x for x in run_times if x<=t)]))
            entries['nearest'].append((t,[min(run_times,key=lambda x:abs(t-x))]))
            adjacent={max(x for x in run_times if x<=t),min(x for x in run_times if x>=t)}
            for name in ('linear','held_linear'):
                entries[name].append((t,adjacent))
    assert result['coverage']==dict(scheduled=73,outside=2,invalid=19,break_between=9,
                                    supported=43,no_available=15)
    for method,items in entries.items():
        waits=[max(0,max(src)+25-t) for t,src in items]
        assert result['methods'][method]==dict(rows=len(items),max_wait_ns=MS*max(waits),
            future_capture=sum(max(src)>t for t,src in items),
            frames=len({x for t,src in items for x in src}),
            unavailable=0 if method=='held_linear' else sum(q>0 for q in waits))
    for bad in (trace[1:],trace[::-1],trace+trace,trace[:-1]+irregular()[-1:],
                [replace(x,segment=None) for x in trace],
                trace[:2]+[replace(trace[2],capture=trace[2].capture+1)]+trace[3:],
                trace[:4]+[replace(trace[4],run=trace[2].run)]+trace[5:]):
        reject(summarize,bad,*args)
    # At +25 ms the first result has arrived and nearest ties choose it.
    edge=summarize(trace,3*S+25*MS,1,1)
    assert edge['coverage']['no_available']==0
    assert edge['methods']['nearest']['future_capture']==0
    assert edge['methods']['linear']['max_wait_ns']==50*MS
    early=summarize(trace,3*S+25*MS-1,1,1)
    assert early['coverage']['no_available']==1
    assert early['methods']['floor']['max_wait_ns']==1
    assert summarize(trace,3*S+25*MS+1,1,1)['methods']['nearest']['future_capture']==1
    print('PASS 40 regular grids, all 5 rules, irregular replay, breaks, ties and value changes')
    print(result)


if __name__=='__main__':
    assert __debug__
    check()
