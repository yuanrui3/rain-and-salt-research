"""Check the cap with a midpoint rule and scalar material."""
from math import acos,cos,radians,tau,fsum
from test_patch_light import scalar,material,load_model,point,np,Path
from patch_disk import selected,integrate


def check():
    rows = iter(Path(__file__).with_name('patch-disk.txt').read_text().splitlines())
    model = load_model()
    data = selected()
    for mode in ('reference','neural'):
        z = scalar(model,mode,251)
        for i in (33,34,35):
            n,r = material(z[i,8],i,True)
            np.testing.assert_allclose(data[int(i>33)],[*n,r],atol=1e-14,rtol=0)
    high = integrate(data,128)
    worst = 0
    for index,radius in enumerate((0,.25,1,2,5,10)):
        angle,*vals = map(float,next(rows).split())
        assert angle==radius
        np.testing.assert_allclose(vals,high[index],rtol=0,atol=5.1e-10)
        assert vals[2]<=vals[3]+1e-9
        samples = []
        for i in range(256):
            t = acos(1-(i+.5)/256*(1-cos(radians(angle))))
            for j in range(128):
                u,v = [point(row[:3],row[3],t,tau*(j+.5)/128) for row in data]
                samples.append((u,v,abs(u-v)))
        a,b,c = [fsum(x)/len(samples) for x in zip(*samples)]
        worst = max(worst,max(abs(high[index]-[a,b,abs(a-b),c])))
    delta = abs(high-integrate(data,64)).max()
    assert next(rows)==f'change {delta:.9f}' and not list(rows)
    assert abs(worst-.000170929)<5.1e-10
    assert max(worst,delta)<=.002


if __name__=='__main__':
    check()
