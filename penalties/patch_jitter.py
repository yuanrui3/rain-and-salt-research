"""Minimum displacement-limited dictionaries for a jittered minute clock."""
from patch_guard import np,N,GRID,load_model,fixture
from cell import rates

T = np.arange(11041)
RADIUS = np.abs((T+30)%60-30)
COST = 11041*2*26


def boundaries(events,step):
    speed = rates(events)[0]/3600
    assert len(speed)==26
    at = T if not step else T-T%step
    loss = 1000*at[:,None]*speed
    inner = (loss>=1600)&(loss<1600+N-1)
    assert abs(loss[inner]-np.rint(loss[inner])).min()>1e-8
    i,j = np.where(inner)
    cut = np.floor(loss[i,j]).astype(int)-1599
    key = ((RADIUS[i]*11041+i)*2+int(step!=0))*26+j
    earliest = np.full(N,31*COST,int)
    np.minimum.at(earliest,cut,key)
    return earliest


def rows(first):
    radius = first//COST
    for level in range(31):
        cut = np.r_[0,np.flatnonzero(radius<=level),N]
        count = int(((np.diff(cut)+6)//7).sum())
        width = (count-1).bit_length()
        witness = [-1]*4
        if level and width>last:
            boundary = np.flatnonzero(radius==level)[0]
            half,event = divmod(first[boundary]%COST,26)
            second,kind = divmod(half,2)
            witness = [boundary,second,kind*10,event]
        last = width
        yield level,len(cut)-1,count,width,*witness


if __name__=='__main__':
    e = fixture(load_model())[2]
    assert (rates(e['cold'])[0]<0).all()
    a,b = [boundaries(e['thaw'],step) for step in (0,10)]
    for name,data in [('continuous',a),('held',b),('joint',np.minimum(a,b))]:
        result = list(rows(data))
        for row in result:
            print(name,*row)
        print('last',name,*(max((r[0] for r in result if r[3]<=k),default=-1) for k in (12,13)))
