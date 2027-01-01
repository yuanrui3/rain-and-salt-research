"""Small exact clock controls for pairing.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from align import Camera,Prediction
from pairing import closest,pairing


def check():
    assert [closest([10,20],t) for t in (1,10,15,16,30)]==[0,0,0,1,1]
    def cameras(offset):
        return [Camera(i+offset,i*50,i*50+10,i*50+11) for i in (1,2,3)]
    def pred(i):
        return Prediction(i,i+100,i*50+10,i*50+50,(.1,.2,.3,.4),False)
    rows=cameras(0),cameras(100),[pred(i) for i in (0,1,2)]
    result=pairing(*rows)
    assert result['camera_minus_model_index']==[(-1,-1,2)]
    assert result['unmatched']=={'first_narrow_before':1,'first_wide_before':1}
    for name,c in result['methods'].items():
        if name in ('ordinal','nearest_message'):
            assert c==dict(different=2,missing=0,later=2,same=0)
        else:
            assert c==dict(different=0,missing=0,later=0,same=2)
    try:
        pairing(rows[0][::-1],*rows[1:])
    except ValueError:
        pass
    else:
        raise AssertionError('unsorted camera accepted')
    print('PASS first edge, unequal IDs, ordinal shift, nearest future, exact tie, as-of and order controls')


if __name__=='__main__':
    assert __debug__
    check()
