"""Follow the paired normal maps through the frozen lighting probes."""
import numpy as np
from pair_light_controls import light, scores, audit
from normal_pair import MODES, encode, decode, metrics


def lines(t, material, source, archive):
    normals = source[..., :3]
    roughness = source[..., 3]
    target, count = light(normals, roughness)
    yield ' '.join(map(str, ('clip',t,material,'source',*count)))
    for name in MODES:
        args = name, 'Split', False
        pair = encode(normals,*args)
        if len(pair) != 476:
            raise ValueError('payload length')
        restored = decode(pair,*args)
        e,d,c,down = metrics(normals,restored)
        if down:
            raise ValueError('downward reconstruction')
        np.testing.assert_allclose((e,d,c), archive[t,material,'Split','out',name][:3],
                                   rtol=0,atol=2e-14)
        pred, count = light(restored,roughness)
        yield ' '.join(map(str, ('clip',t,material,name,*count)))
        for width in (0,5):
            result = scores(target,pred,width)
            audit(target,pred,width,result)
            for key,values in result.items():
                yield f'score {t} {material} {name} {width} {key} '+' '.join(
                    format(v,'.17g') for v in values)


def references():
    import sys
    from pair_light_controls import ROOT
    from pair_decisions import HERE, parse
    sys.path.insert(0,str(ROOT/'shift'))
    from measure import originals, compare
    prior = parse((HERE/'pair_scores.txt').read_text().splitlines())
    fit = compare.trial.fit(*compare.trial.training())
    np.testing.assert_array_equal(compare.ref.POINTS,compare.f.XY)
    for t in (2,8,12,14,16):
        prior_fields = originals(t,fit)
        states, target = compare.matched(t)
        np.testing.assert_array_equal(states>0,compare.ref.oracle(t)[0]>0)
        for name in ('analytic','table','neural'):
            original = prior_fields['target' if name=='analytic' else name]
            source = target if name=='analytic' else compare.render(states,name,fit)
            np.testing.assert_array_equal(original.reshape(2,221,4),source)
            yield t,name,source,prior


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for args in references():
        for row in lines(*args):
            print(row)
