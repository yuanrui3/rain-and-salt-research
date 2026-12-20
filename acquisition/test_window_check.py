"""Only fabricated errors and fixed frost levels. No physical history."""
import numpy as np
from window_check import audit_direction,scalar_row,verify_scores
from window_scores import scores
import study


def test():
    model = study.load_model()
    for mode in ('reference','neural'):
        for f in (0,.125,.5,.875,1):
            channels = study.shade(study.evaluate(study.UV,f,0,1,model,mode))
            study.same(scalar_row(f,mode),channels.ravel())
    rng = np.random.default_rng(1375)
    for _ in range(20):
        field = rng.uniform(-1,1,(4,64))
        values = scores(field)
        verify_scores(field,values)
        for j in range(6):
            bad = list(values)
            bad[j] += .0001
            try:
                verify_scores(field,bad)
            except AssertionError:
                continue
            raise AssertionError('corrupted error decomposition accepted')
    ref = {(90,'close'):(.1,.3),(120,'close'):(.3,.1),
           (90,'matching'):(.1,.1),(120,'matching'):(.1,.1)}
    audit_direction(ref,ref)
    for key in ref:
        bad = dict(ref)
        bad[key] = (.2,.2)
        try:
            audit_direction(ref,bad)
        except AssertionError:
            continue
        # Setting the middle value can preserve the original sign.
        assert key[1]=='close'
        bad[key] = ref[(210-key[0],key[1])]
        try:
            audit_direction(ref,bad)
        except AssertionError:
            continue
        raise AssertionError('lost direction accepted')


if __name__=='__main__':
    test()
    print('PASS scalar fields, component checks and independent directions')
