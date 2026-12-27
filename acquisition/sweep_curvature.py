"""Average quadratic loss coefficients from fixed temporal moments."""
import numpy as np
import sweep_transfer as transfer
from sweep_joint import designs,table

U = np.array([[1,1,1,1],[-3,-1,1,3],[1,-1,-1,1],[-1,3,-3,1]],float)
SIGNS = np.array([-1,1,1,-1])


def moments():
    matrices = []
    for lamp in range(4):
        starts,slopes = [],[]
        for _,d in designs():
            w = table(d)[:,:,:,:,:,lamp]
            slots = np.eye(4)[np.array(d)[:,lamp]]
            response = (w @ slots)*SIGNS[None,None,None,:,None]
            starts.append(response[0].reshape(-1,16))
            slopes.append(3*(response[2]-response[0]).reshape(-1,16))
        x,y = np.vstack(starts),np.vstack(slopes)
        matrices.append(np.stack([y.T @ y,x.T @ y+y.T @ x])/len(y))
    np.testing.assert_allclose(matrices,np.repeat([matrices[0]],4,axis=0),atol=1e-14,rtol=0)
    return matrices[0]


def components(data,mats):
    series = (data[:,1:]-data[:,:1]).reshape(4,4,-1)
    coef = np.einsum('pt,btn->pbn',U/(U*U).sum(axis=1)[:,None],series)
    x = np.einsum('pbn,pt->pbtn',coef,U).reshape(4,16,-1)
    return np.einsum('pin,kij,qjn->kpq',x,mats,x,optimize=True)/x.shape[-1]


def report(check=None):
    mats = moments()
    for mode in ('reference','neural'):
        for byte in (False,True):
            counts = [0]*3
            print(mode,'byte' if byte else 'continuous')
            for k in range(2,15):
                data = transfer.images(k,mode,byte)
                result = components(data,mats)
                if check:
                    check(data,result)
                a,b = result
                diff = a[2,2]-a[3,3]
                counts[0 if diff>1e-18 else 1 if diff< -1e-18 else 2] += 1
                print(k,*(format(0. if abs(x)<1e-24 else x,'.9g') for x in (a[2,2],a[3,3],b[2,2],b[3,3],b[0,2]+b[2,0])))
            print('even-odd-tie',*counts)


if __name__=='__main__':
    report()
