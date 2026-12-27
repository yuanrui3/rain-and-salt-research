"""Full defrost lighting pipeline on a constructed training grid."""
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
import numpy as np
import replay
import aligned_response as ar
from alignment_summary import summary
from test_aligned_pipeline import fixture,banks,target
from test_aligned_response import refused
import defrost_score as score
from defrost_report import report


def cached(fn):
    memo = []
    def same(*args):
        if not memo:
            memo.extend(fn(*args))
        return iter(memo)
    return same


def test():
    f = np.tile([[0.,1.],[0.,0.]],(512,1,1))
    with TemporaryDirectory() as td:
        here = Path(td)/'texture'
        here.mkdir()
        fixture(here,f)
        # Reuse only the fabricated data across the eight identical tile slots.
        with (patch.object(ar,'HERE',here),
              patch.object(score,'HERE',here),
              patch.object(ar,'maps',banks),
              patch.object(ar,'tile',cached(ar.tile)),
              patch.object(score,'measure',cached(score.measure)),
              patch.object(replay,'reference',lambda t:np.broadcast_to(0.,(31,128,128,4))),
              patch.object(replay,'target',target),
              patch.object(replay,'second_target',target),
              patch.object(replay.contrast,'inputs',lambda:{2:f})):
            raw = summary(*ar.collect())
            (here/'aligned.txt').write_text(raw)
            actual = list(score.collect())
            assert len(actual)==16
            text = '\n'.join(score.lines(actual))
            md = report(text,raw)
            damaged = text.splitlines()
            parts = damaged[2].split()
            parts[3] = parts[5] = "1"
            damaged[2] = " ".join(parts)
            refused(lambda:report("\n".join(damaged),raw))
            assert 'comparisons? No.' in md and '| Z | 15 | 1 | 0 | 15 | 1 | 0 |' in md
            assert 'Z (3, 1)' in md
            for o,a,counts in actual:
                assert counts[0,7]==8*512*64 and counts[2].sum()==0
                if o==(3,1):
                    np.testing.assert_array_equal(a[0],a[1])
                else:
                    assert np.max(abs(a[1]))==0
                    assert abs(a[0,0,0]-.02)<1e-12
            refused(lambda:report(text+'\nextra',raw))
            refused(lambda:report(text.replace('0 0 Z ','1 0 Z '),raw))
            refused(lambda:report(text.replace('0 0 Z ','0 0 Z -1 '),raw))
            original = score.controls(raw)
            key = ((0,0),ar.TILES[0])
            for corrupt in (dict(list(original.items())[1:]),
                            {**original,key:((0.,0.),original[key][1])},
                            {**original,key:(original[key][0],(0,)*6)}):
                with patch.object(score,'controls',lambda _:corrupt):
                    refused(lambda:list(score.collect()))
            with patch.object(score,'measure',lambda *_:iter([])):
                refused(lambda:list(score.collect()))
            f[:] = f[:,::-1,::-1].copy()
            refused(lambda:list(score.collect()))
    print('PASS invented 512-night lamp grid, tie, signed and clamped, archive and branch controls')


if __name__=='__main__':
    test()
