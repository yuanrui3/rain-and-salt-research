"""Validate signed endpoint contrasts, each swap and every constrained dual."""
from weather_join_late import HERE,PLAN,sha256,data,assign,METHODS,FIELDS,Q,np,build,fmt,I,J
from test_weather_join_storm import decode,total

assert __debug__ and sha256((HERE/'WeatherJoinLatePlan.md').read_bytes()).hexdigest()==PLAN
def check_optimum(z,mask,orders):
    for matrix,ok,p in zip(z,mask,orders,strict=True):
        _,x,y=assign(np.where(ok,matrix,1+32*max(map(abs,matrix.flat))).tolist())
        assert sorted(p)==list(range(16))
        assert all(ok[i,j] and x[i]+y[j]==matrix[i,j] for i,j in enumerate(p))
        assert all(x[i]+y[j]<=matrix[i,j] for i,j in zip(*np.where(ok)))

def contrasts(pair,source,sel):
    f,target=pair
    def diff(a):
        return a[:,2,:,None,sel]-a[:,3,None,:,sel]-(a[:,0,:,None,sel]-a[:,1,:,None,sel])
    return diff(f)-diff(target) if source=='residual' else diff(f)

def main():
    records=data()
    archive=iter((HERE/'weather-join-late.txt').read_text().splitlines()[1:])
    registered=(HERE/'weather-join.txt').read_text().splitlines()[1:]
    for source in ['residual','raw']:
        tables=build(records,source)
        direct={k:[contrasts(records[m],source,sel) for m in METHODS] for k,sel in FIELDS.items()}
        coarse={k:np.all(v[2]==0,axis=-1) for k,v in direct.items()}
        for field,(unit,(a,b,_)) in tables.items():
            z=b-a
            ref=next(line.split() for line in registered if line.startswith(field+' registered '))
            diagonal=np.arange(16)
            h=np.arange(164)[:,None]
            for v,expected in zip(direct[field],ref[4:7],strict=True):
                actual=np.sqrt(np.mean(np.sum(v[:,diagonal,diagonal]**2,axis=-1)))
                np.testing.assert_allclose(actual,float(expected),atol=1e-12,rtol=0)
            primary=[np.sum(v*v,axis=-1) for v in direct[field][:2]]
            raw=primary[1]-primary[0]
            default=raw[:,diagonal,diagonal].sum()
            all_swaps=[]
            base=z[:,diagonal,diagonal].sum()
            for i,j in zip(I,J):
                exact=base+(z[:,i,j]-z[:,i,i])+(z[:,j,i]-z[:,j,j])
                other=default-raw[:,i,i]-raw[:,j,j]+raw[:,i,j]+raw[:,j,i]
                np.testing.assert_allclose(np.array(exact,dtype=float)/(unit*2624),other/2624,
                                           atol=1e-16,rtol=0)
                all_swaps.append(exact)
            swaps=np.stack(all_swaps,axis=1)
            for label,ok in [('all',np.ones_like(coarse[field])),('channel',coarse[field]),
                             ('combined',coarse['normal']&coarse['rough'])]:
                row=next(archive).split()
                assert row[:3]==[source,field,label]
                allowed=ok.sum(axis=(1,2))-16
                assert list(map(int,row[3:5]))==[allowed.sum(),sum(allowed>0)]
                orders=decode(row[-1])
                check_optimum(z,ok,orders)
                assert fmt(Q(total(z,orders),unit*2624))==row[5]
                def rms(v):
                    return np.sqrt(np.mean(np.sum(v[h,diagonal,np.array(orders)]**2,axis=-1)))
                values=[rms(v) for v in direct[field][:2]]+[rms(direct[k][2]) for k in FIELDS]
                np.testing.assert_allclose(values,list(map(float,row[6:10])),atol=1e-12,rtol=0)
                assert abs(values[1]**2-values[0]**2-float(row[5]))<1e-12
                positions=np.argwhere(ok[:,I,J]&ok[:,J,I])
                candidates=[(swaps[i,j],i,I[j],J[j]) for i,j in positions]
                assert list(map(int,row[10:13]))==[len(candidates),sum(x[0]<0 for x in candidates),
                                                   sum(x[0]==0 for x in candidates)]
                v,*idx=min(candidates)
                assert row[13:15]==[','.join(map(str,idx)),fmt(Q(v,unit*2624))]
    assert not list(archive)

if __name__=='__main__':
    main()
