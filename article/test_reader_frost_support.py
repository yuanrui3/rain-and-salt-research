"""Check the group labels, unconditional denominator and contrast sign."""
from reader_frost_support import data,score,counts,partition,ms,GROUPS,ARMS,main
from reader_coarse import codes,smooth,UV,ice,HERE,redirect_stdout,StringIO,np
from math import fsum

assert __debug__
c=np.array([[0,25,26,102,153,204,255]],dtype=np.uint8)
on=np.ones_like(c,dtype=bool)
assert counts(c,on)==(0,2,5,4)
assert counts(c,~on)==(7,0,0,0)
assert list(partition(np.array([[0,0],[0,1],[1,1]],bool),
                      {'a':np.array([[1,1],[0,26],[27,30]]),
                       'b':np.array([[1,1],[2,27],[25,40]])}))==list(GROUPS)
a=np.zeros((1,4,2,4))
a[0,0,:,3]=[1,-1]
a[0,3,:,3]=[1,-1]
a[0,2,0,:3]=[3,4,0]
np.testing.assert_array_equal(ms(a),[[4,12.5]])

ref,q=data()
active,tab,labels,losses=score(ref,q)
net=ice.load_model()
totals={k:[] for k in tab}
for i,r in enumerate(ref):
    outside=False
    gates=[]
    for j,state in enumerate(r):
        cover,f=codes(state)
        g=smooth((cover/255.-.04)/.90)
        gates.append(g)
        assert active[i,j]==(g>0) and f==tab['reference'][i,j]
        if g>0:
            totals['reference'].append(f)
            outside|=f<=25
    for arm in ARMS:
        samples=[]
        for j,point in enumerate(q[arm][i]):
            f=codes(point)[1]
            key=arm+('_early' if j<2 else '_late')
            assert f==tab[key][i,j%2]
            g=gates[j%2]
            if g>0:
                totals[key].append(f)
                outside|=f<=25
            z=ice.evaluate(UV,f/255,100,g,net,'neural')
            if not g:
                assert np.all(z==[0.,0.,1.,.09])
            samples.append(z)
        rows=[]
        wet_early,dry_early,wet_late,dry_late=samples
        for site in range(16):
            d=[fsum([wet_late[site,k],-dry_late[site,k],-wet_early[site,k],dry_early[site,k]])
               for k in range(4)]
            rows.append((d[3]**2,fsum(t*t for t in d[:3])))
        np.testing.assert_allclose(losses[arm][i],[fsum(col)/16 for col in zip(*rows)],rtol=1e-10,atol=1e-18)
    assert labels[i]==('closed' if not any(gates) else 'outside' if outside else 'inside')
for k,v in totals.items():
    low=sum(f/255<.1 for f in v)
    hits=sum(f/255 in (.1,.25,.4,.6,.8,1.) for f in v)
    assert counts(tab[k],active)==(328-len(v),low,len(v)-low,hits)
with redirect_stdout(StringIO()) as buf:
    main()
current=buf.getvalue().splitlines()
lines=(HERE/'reader-frost-support.txt').read_text().splitlines()
assert len(lines)==len(current)==16 and current[:9]==lines[:9] and current[12:]==lines[12:]
for old,new in zip(lines[9:12],current[9:12],strict=True):
    assert old.split()[:2]==new.split()[:2]
    np.testing.assert_allclose(list(map(float,old.split()[2:])),list(map(float,new.split()[2:])),rtol=1e-10,atol=0)
for k in range(4):
    squared=fsum(float(row.split()[k+2]) for row in lines[9:12])
    assert abs(squared**.5-float(lines[12+k].split()[-1]))<5.01e-12
