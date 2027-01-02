"""Invented offline track metadata. No log or image dependencies."""
from dataclasses import replace
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import Camera
from video_index import Scope, Stream, Track, Index, Decoded, audit_track


def main():
    if not __debug__:
        raise RuntimeError('assertions required')
    s = Scope('invented',2,'wide')
    t = Track(s,7,'asset-b')
    v = Decoded(s,'asset-b',3)
    a = tuple(Camera(f,f*100,f*100+10,f*100+20) for f in (10,12,15))
    b = tuple(Index(7,i,x.frame,x.sof,x.eof,True,'fullHEVC') for i,x in enumerate(a))

    def read(c=a, e=b, video=v, track=t, left=s, right=s):
        return audit_track(track,Stream(left,c),Stream(right,e),video)

    def reject(**kw):
        try:
            read(**kw)
        except ValueError:
            return
        raise AssertionError('accepted malformed or differently scoped input')

    def change(rows, **kw):
        return rows[0],replace(rows[1],**kw),rows[2]

    expected = dict(camera_rows=3,index_rows=3,decoded=3,camera_only=0,index_only=0,
                    invalid_pairs=0,clock_mismatches=0,metadata_matches=3,
                    missing_positions=0,outside_positions=0,consistent=True)
    for rows in permutations(b):
        assert read(e=rows)==expected
    for i in range(8):
        for j in range(8):
            c = tuple(x for k,x in enumerate(a) if i & (1<<k))
            e = tuple(x for k,x in enumerate(b) if j & (1<<k))
            both = bin(i & j).count('1')
            assert read(c,e)==dict(expected, camera_rows=len(c), index_rows=len(e),
                                  camera_only=len(c)-both, index_only=len(e)-both,
                                  metadata_matches=both, missing_positions=3-len(e),
                                  consistent=(i==j==7))
    assert not read((),(),replace(v,count=0))['consistent']
    for positions, lost in (((0,3,4),2), ((1,2,3),1)):
        e = tuple(replace(x,position=k) for x,k in zip(b,positions))
        assert read(e=e)==dict(expected,missing_positions=lost,outside_positions=lost,
                               consistent=False)
    assert read(e=change(b,eof=b[1].eof+1,valid=False))==dict(
        expected,invalid_pairs=1,clock_mismatches=1,metadata_matches=2,consistent=False)
    assert read(c=change(a,valid=False))['metadata_matches']==2
    assert read(c=change(a,sof=a[1].sof-1))['clock_mismatches']==1
    assert read(video=replace(v,count=2**32))['missing_positions']==2**32-3
    for edit in (dict(role='narrow'),dict(source='other'),dict(logger_segment=7),
                 dict(logger_segment=2.0),dict(role='cabin')):
        wrong = replace(s,**edit)
        reject(left=wrong)
        reject(right=wrong)
        reject(video=replace(v,scope=wrong))
        reject(track=replace(t,scope=wrong))
    reject(video=replace(v,asset='other'))
    reject(track=replace(t,encoder_segment=2))
    reject(c=a[::-1])
    reject(c=change(a,logged=a[1].eof-1))
    reject(c=change(a,valid=1))
    reject(e=tuple(replace(x,position=2-x.position) for x in b))
    for edit in (dict(encoder_segment=2),dict(position=0),dict(position=True),dict(position=2**32),
                 dict(encoder_segment=2**31),dict(frame=10),dict(frame=12.0),dict(valid=0),
                 dict(sof=0),dict(eof=2**64),dict(codec='qcameraH264'),dict(codec='livestreamH264')):
        reject(e=change(b,**edit))
    for count in (True,3.0,-1,2**32+1):
        reject(video=replace(v,count=count))
    # Picture names stand in for contents. Only the declared tag and count reach the audit.
    original = ('picture-a','picture-b','picture-c')
    substitute = ('picture-a','other-picture','picture-c')
    assert original != substitute and len(original)==len(substitute)
    reject(video=Decoded(s,'replacement',len(substitute)))
    honest = read(video=Decoded(s,'asset-b',len(original)))
    mislabeled = read(video=Decoded(s,'asset-b',len(substitute)))
    assert honest == mislabeled == expected
    print('PASS 6 index orders, 64 joint omissions, position, timing, role and schema controls')
    print('LIMIT an unreported substitution with the same declared tag and count is invisible')


if __name__=='__main__':
    main()
