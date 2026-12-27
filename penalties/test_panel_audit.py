"""Keep the original numerical check visible and verify the ring comparison."""
import sys
from patch_panel import np,study,response,MODES
from panel_reference import ordinary,reference,compare


def run():
    modes = iter(MODES)
    def verify(x,jac):
        mode = next(modes)
        assert x.shape==(192,3) and jac.shape==(192,33,3)
        for fn in (ordinary,reference):
            np.testing.assert_allclose(fn(x),response(x),atol=1e-10,rtol=1e-10)
        for name,errors,bad in compare(x,jac):
            assert np.isfinite(errors).all()
            print(mode,name,'violations',len(bad),'maximum absolute difference',errors.max(),file=sys.stderr)
            for i,j,k in bad:
                print('row lamp component difference',i,j,k,errors[i,j,k],file=sys.stderr)
            if name=='original':
                assert all(j==0 for i,j,k in bad),'unexpected disagreement inside a scored ring'
            else:
                assert len(bad)==0
        assert np.all(np.linalg.matrix_rank(jac[:,:1])<=1)
    study(verify)


if __name__=='__main__':
    run()
