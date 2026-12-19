"""Preflight uses only the public training templates and archived comparisons."""
import contextlib
import io
from unittest.mock import patch
import numpy as np
import generator
import score


def check_thresholds():
    assert np.array_equal(score.comp.MARGINS,[.001,.001,.00005,.005,.00005,.005])
    limits=score.comp.MARGINS
    assert not score.margins(limits).any()
    assert score.margins(np.nextafter(limits,-np.inf)).all()
    for i in range(6):
        x=limits.copy()*.5
        x[i]=limits[i]
        assert not score.margins(x).all()
    yes=[.005,.10,-.001,.002,.0001,np.ones(2)]
    assert score.decisions(*yes)
    for i in range(5):
        args=yes.copy()
        args[i]=0.
        assert not score.decisions(*args)
    for other in ([1.,0.],[0.,1.]):
        assert not score.decisions(*yes[:-1],np.array(other))


def check_training():
    start,pre,post=generator.weather()
    a,b,c=score.base.weather()
    assert a.shape==(96,17,2)
    np.testing.assert_array_equal(np.broadcast_to(start,a.shape),a)
    np.testing.assert_array_equal(pre,b)
    np.testing.assert_array_equal(np.stack(post),np.stack(c))
    np.testing.assert_array_equal(generator.sites(),score.comp.SITES)
    for func in (generator.weather,generator.sites):
        try:
            func(development='other')
        except TypeError:
            pass
        else:
            raise AssertionError('Unexpected split accepted')
    print('PASS 96 training storms, initial states, all six ordered blocks and 16 sites')
    print('PASS disjoint site families by reduced denominators, invalid modes rejected')


def check_reports():
    with contextlib.redirect_stdout(io.StringIO()) as buffer:
        output=score.single_pass(False)
    archived=(score.HERE.parent/'integration'/'results.txt').read_text()
    for calm,(a,b,detail) in zip((True,False),output,strict=True):
        score.replay.archived(a,calm)
        section=archived.split('\nCalm\n' if calm else '\nWind\n')[1]
        for tag,measure in (('Continuous',a),('Two seconds',b)):
            rows=section.split('\n'+tag+'\n',1)[1].splitlines()[1:7]
            for line,(label,val) in zip(rows,measure.items(),strict=True):
                assert line[:15].strip()==label
                np.testing.assert_allclose(val.mean(0),np.fromstring(line[15:],sep=' '),
                                           atol=5.001e-10,rtol=0)
    ok,passed,result=detail
    assert ok and passed.tolist()==[True,True,False,True,False,True]
    costs=(score.HERE.parent/'inverse-cost'/'results.txt').read_text()
    rows=costs.split('margin    within\n')[1].splitlines()[:6]
    for line,name,vals in zip(rows,score.comp.LABELS,zip(*result),strict=True):
        assert line[:12].strip()==name
        np.testing.assert_allclose(vals,np.array(line[12:].split()[:3],float),
                                   atol=5.001e-10,rtol=0)
    report=buffer.getvalue()
    assert report.count('Independent physical and material checks passed')==2
    print('PASS 144 archived mean errors and 18 archived paired estimates and limits')
    print('PASS 32 scalar paths, 192 storm score pairs, 16 registered surface checks')
    print('PASS storm weights and percentile draws, dense history passes on training')
    print('PASS both training roughness margins remain unresolved, other four pass')


def preflight():
    rng=np.random.default_rng
    seen=set()
    allowed=set(range(16)) | {100,7331,8361,9182,41901,41904}
    def guard(seed):
        if seed not in allowed:
            raise RuntimeError('Disallowed random input for training check')
        seen.add(seed)
        return rng(seed)
    with patch.object(np.random,'default_rng',guard), patch.object(
            generator, 'load_storms', side_effect=AssertionError('Training only')):
        check_thresholds()
        print('PASS strict cost margins and all criteria for history including both replay signs')
        check_training()
        check_reports()
        assert seen==allowed
    print('PASS training-only RNG allowlist. Development inputs blocked during preflight.')
