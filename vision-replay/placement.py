"""Hold the cameras and observations fixed, move one delayed report."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_windows import fixture,run,S,MS
from exposure_audit import inspect

CLEAR=6025*MS
STOP=CLEAR+2*S
BITS=(1,1,0,0,0,0)
PERSIST,CURRENT=BITS[:-1],BITS[1:]


def score(frames):
    loss=0
    errors=[]
    assert len(frames)==len(CURRENT)==5
    for (a,b),old,now in zip(frames,PERSIST,CURRENT):
        low,high=min(a.sof,b.sof),max(a.eof,b.eof)
        for boundary in (CLEAR,STOP):
            assert high<boundary or low>=boundary
        y=int(high<CLEAR)
        loss+=(old-y)**2-(now-y)**2
        if low>=CLEAR and high<STOP:
            errors.append(old-now)
    return F(loss,5),F(sum(errors),len(errors)),len(errors)


def case(at,delay):
    def adjust(i,kind,row):
        if kind!='model':
            return row
        return replace(row,logged=row.eof+(delay if i==at else 25)*MS)
    rows=fixture(last=121,transform=adjust)
    streams=[[x for k,x in rows if k==name] for name in ('narrow','wide','model')]
    base,hist=inspect(*streams)
    assert base['eligible']==122
    slots,_,_=run(rows)
    assert [s.tick for s in slots]==[j*S for j in range(5,10)]
    assert all(s.status=='ready' and s.tick==s.anchor.capture for s in slots)
    reference=[]
    substitute=[]
    for slot in slots:
        j=slot.anchor.ordinal
        m=streams[2][j]
        assert slot.anchor.available==m.logged
        pair=[]
        wrong=[]
        for stream,key in zip(streams[:2],(m.frame,m.extra)):
            frame,=[x for x in stream if x.frame==key]
            assert frame.logged<=m.logged
            newest=max((x for x in stream if x.logged<=m.logged),key=lambda x:x.logged)
            assert newest.frame==key+int(j==at and delay>=55)
            pair.append(frame)
            wrong.append(newest)
        reference.append(tuple(pair))
        substitute.append(tuple(wrong))
    return (base,hist),tuple(s.features for s in slots),score(reference),score(substitute)


def check():
    _,features,truth,ordinary=case(None,25)
    assert truth==ordinary==(F(-1,5),0,2)
    print('ID and ordinary as-of',truth)
    for delay in (54,55,56):
        reference=None
        outcomes=Counter()
        exceptions=[]
        for at in range(40,120):
            report,inputs,right,wrong=case(at,delay)
            if reference is None:
                reference=report
            assert report==reference and inputs==features and right==truth
            outcomes[wrong]+=1
            if wrong!=truth:
                exceptions.append((at,wrong))
        # Derived after the run from the two brackets containing a boundary.
        expected=[] if delay<55 else [(60,(F(1,5),F(1,3),3)),(100,(F(-1,5),0,1))]
        assert exceptions==expected and outcomes[truth]==80-len(expected)
        hist=reference[1]['as_of_message']
        disagreements=sum(x['count'] for x in hist if x['narrow'].startswith('other/'))
        assert disagreements==int(delay>=55)
        print(delay,'ms',outcomes,'exceptions',exceptions)


if __name__=='__main__':
    assert __debug__
    check()
