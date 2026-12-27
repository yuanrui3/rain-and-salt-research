"""Solid-angle average of the selected packed highlight."""
from patch_light import np,outputs,load_model,MODES

RADII = (0,.25,1,2,5,10)


def selected():
    model = load_model()
    rows = []
    for mode in MODES:
        fmt,n,r = list(outputs(model,mode))[1]
        assert fmt=='packed'
        row = np.column_stack((n[:,3,8],r[:,3,8]))
        np.testing.assert_array_equal(row[1],row[2])
        rows.append(row)
    np.testing.assert_array_equal(*rows)
    return rows[0][:2]


def integrate(data,k):
    z,w = np.polynomial.legendre.leggauss(k)
    phi = np.arange(2*k)*np.pi/k
    n = data[:,:3]
    a = data[:,3:4]**4
    d = n[:,2:3]
    table = []
    for radius in RADII:
        mu = 1-(1-z[:,None])*(1-np.cos(np.deg2rad(radius)))/2
        tangent = np.sqrt(1-mu**2)
        lights = np.stack([tangent*np.cos(phi),tangent*np.sin(phi),np.broadcast_to(mu,(k,2*k))])
        c = n @ lights.reshape(3,-1)
        assert c.min()>0
        h = np.sqrt((1+lights[2].ravel())/2)
        b = (d+c)/(2*h)
        def denom(x):
            return x+np.sqrt(a+(1-a)*x*x)
        y = c*a*(.04+.96*(1-h)**5)/(np.pi*(1+(a-1)*b*b)**2*denom(d)*denom(c))
        left,right,gap = (np.vstack((y,abs(y[0]-y[1]))).reshape(3,k,-1).mean(axis=2)@w)/2
        table.append([left,right,abs(left-right),gap])
    return np.array(table)


if __name__=='__main__':
    data = selected()
    y = integrate(data,128)
    for radius,row in zip(RADII,y):
        print(radius,*(f'{x:.9f}' for x in row))
    print('change',f'{abs(y-integrate(data,64)).max():.9f}')
