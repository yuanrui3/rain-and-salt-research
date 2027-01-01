"""No recordings. Test the join against the known placement controls."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from label_join import Capture,join
from support import Schedule,bind,evaluate
from test_windows import S,MS,fixture
from placement import CLEAR,PERSIST,CURRENT

SOURCE='invented-alpha'
PLAN=Schedule('part-1',5*S,5)


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('accepted unsupported evidence')


def annotate(i):
    # Camera-only construction, without replay keys, scores or prediction times.
    end=(3000+50*i)*MS
    start=end-4*MS
    capture=Capture(SOURCE,'part-1',10+i,100+i,start,end,start,end)
    assert end<CLEAR or start>=CLEAR
    return capture,int(end<CLEAR)


def trial(index,delay):
    def move(i,kind,r):
        if kind!='model':
            return r
        return replace(r,logged=r.eof+(delay if i==index else 25)*MS)
    rows=fixture(last=121,transform=move)
    left,right,models=([x for kind,x in rows if kind==name] for name in ('narrow','wide','model'))
    records=bind(PLAN,left,right,models,models[-1].logged)
    keys=tuple(k for k,_ in records)
    assert len(keys)==5 and all(k.status=='ready' for k in keys)
    substitute=[]
    for key in keys:
        a,b=[max((r for r in stream if r.logged<=key.image.available),key=lambda r:r.logged)
             for stream in (left,right)]
        capture,y=annotate(a.frame-10)
        assert (capture.wide,capture.wide_start,capture.wide_end)==(b.frame,b.sof,b.eof)
        substitute.append((capture,y))
    return keys,tuple(substitute)


def score(keys,labels):
    return evaluate(PLAN,keys,tuple(zip(keys,PERSIST)),tuple(zip(keys,CURRENT)),labels,
                    CLEAR-1,CLEAR,9*S,mode='interval',limits=(4*MS,0))


def check():
    original=tuple(annotate(i) for i in (40,60,80,100,120))
    for delay in (54,55,56):
        rejected=same=0
        for at in range(40,120):
            keys,sub=trial(at,delay)
            good=join(SOURCE,keys,reversed(original))
            result=score(keys,good)
            assert (result.brier,result.rate_delta(),result.recovery)==(F(-1,5),0,(2,3))
            expected=delay>=55 and at in (40,60,80,100)
            if expected:
                reject(join,SOURCE,keys,sub)
                rejected+=1
                same+=all(a[1]==b[1] for a,b in zip(original,sub))
            else:
                assert join(SOURCE,keys,sub)==good
            if delay==55 and at==100:
                # Incorrect workaround for illustration only. Provenance is gone.
                lost=tuple((k,value) for k,(_,value) in zip(keys,sub))
                assert sub[3]!=original[3] and sub[3][1]==original[3][1]==0
                assert lost==good and score(keys,lost)==result
        assert (rejected,same)==((0,0) if delay==54 else (4,3))
        print(delay,'ms, accepted',80-rejected,'rejected',rejected,'unchanged labels among rejected',same)
    keys,_=trial(100,55)
    x,y=original[0]
    for field in ('main','wide','main_start','main_end','wide_start','wide_end'):
        for altered in (getattr(x,field)+1,float(getattr(x,field))):
            reject(join,SOURCE,keys,((replace(x,**{field:altered}),y),)+original[1:])
    for altered in (replace(x,source='another'),replace(x,segment='part-2'),
                    replace(x,wide=original[1][0].wide)):
        reject(join,SOURCE,keys,((altered,y),)+original[1:])
    for bad in (original[:4],original+original[:1],original+(annotate(121),),
                ((x,True),)+original[1:],((x,2),)+original[1:]):
        reject(join,SOURCE,keys,bad)
    reject(join,'another',keys,original)
    for i in (0,2):
        gaps=list(original)
        gaps[i]=(gaps[i][0],None)
        result=score(keys,join(SOURCE,keys,gaps))
        assert i not in result.paired and len(result.paired)==4
        assert result.censored==(('unlabeled',) if i==2 else ())
    short=(replace(keys[0],status='short_history'),)+keys[1:]
    assert join(SOURCE,short,original)[0][1]==1
    reject(join,SOURCE,short,original[1:])
    absent=(replace(keys[0],status='missing',image=None),)+keys[1:]
    assert join(SOURCE,absent,original[1:])[0][1] is None
    reject(join,SOURCE,absent,original)
    print('PASS all 240 placements, unchanged-label failure, identity, ordering and missingness')


if __name__=='__main__':
    assert __debug__
    check()
