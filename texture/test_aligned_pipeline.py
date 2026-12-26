"""Check the complete reader and report on invented labeled histories."""
from fractions import Fraction as Q
from json import dumps
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
import aligned_response as ar
from alignment_summary import summary
from check_alignment import verify
from test_aligned_response import refused
import replay


def target(frost,phase):
    return np.broadcast_to([0.,0.,1.,0.],(frost.size,64,4))


def banks(keys):
    clear = np.zeros((16,64,3))
    full = clear.copy()
    full[15,:,0] = .6
    full[15,:,2] = 2.  # 512 times 64 intentional roughness repairs per origin
    for x,y in ar.GRID:
        compact = full if (x,y)==(3,1) else clear
        yield ((full,full),(compact,compact),(clear,clear))


def fixture(root,f):
    with (root.parent/'finer.jsonl').open('w') as out:
        for i in range(len(f)):
            for j in range(2):
                events = [[0]*5+[1-j],[0]*5+[j],[0]*6]
                print(dumps([i,'train',0,events,[[0,*f[i,j]]]]),file=out)
    corner,archive = [],[]
    for t in ar.TILES:
        corner.extend([f'2 normal {t} full .1 .4 .4 0 .2 .1',
                       f'2 normal {t} offset 0 0 0 0 0 0'])
        for x,y in ar.GRID:
            differences = '0 0' if (x,y)==(3,1) else '-.1 -.4'
            archive.append(f'sites {x} {y} {t} {differences} 0')
    archive.append(f'repairs sites 0 {512*64*8*17}')
    (root/'response.txt').write_text('\n'.join(corner))
    (root/'offsets.txt').write_text('\n'.join(archive))


def main():
    f = np.tile([[0.,1.],[0.,0.]],(512,1,1))
    # The invented tiles are identical. Calculate the complete 512-night tile
    # once, then reuse only those invented rows to test the phase controls.
    score = ar.tile
    memo = []
    def same_tile(keys,frost,t,s):
        if not memo:
            memo.extend(score(keys,frost,t,s))
        return iter(memo)
    with TemporaryDirectory() as td:
        here = Path(td)/'texture'
        here.mkdir()
        fixture(here,f)
        with (patch.object(ar,'HERE',here),
              patch.object(ar,'maps',banks),
              patch.object(ar,'tile',same_tile),
              patch.object(replay,'reference',lambda t:np.broadcast_to(0.,(31,128,128,4))),
              patch.object(replay,'target',target),
              patch.object(replay,'second_target',target),
              patch.object(replay.contrast,'inputs',lambda:{2:f})):
            grid,grand,counts,regions,worst,places = verify(summary(*ar.collect()))
            assert (worst,places)==(0,['3,1'])
            assert counts[Q(1,2)]==(15,1,0) and counts[0]==(0,16,0)
            assert regions=={'lower':'empty','higher':'empty'}
            assert abs(grand[4]+Q(3,16))<Q(1,10**12)
            control = here/'offsets.txt'
            before = control.read_text()
            control.write_text(before.replace('repairs sites 0','repairs sites 1'))
            refused(ar.collect)
            control.write_text(before)
            f[:] = f[:,::-1,::-1].copy()
            refused(ar.collect)
    print('PASS 512 invented nights, 128 groups, unique tie, repair total and raw branch permutation')


if __name__=='__main__':
    main()
