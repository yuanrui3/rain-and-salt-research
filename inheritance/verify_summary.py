"""Validate the exported rows and compare FC with the earlier timing archive."""
from decimal import Decimal as D
from itertools import product

EPS = D('1e-11')
TIE = D('1e-9')
CHANNELS = 'ice rime continuous packed rough normal'.split()
STEPS = [(10,3600),(2,3600),(0,3600),(10,60)]


def require(ok,message):
    if not ok:
        raise ValueError(message)


def check_archive(rows,archive):
    lines = [s.split() for s in archive.splitlines() if s.startswith('errors ')]
    header, = [x for x in lines if x[:3]==['errors','method','time']]
    require(len(header)==len(set(header)),'archive columns')
    for step,method in [(3600,'coarse'),(60,'step60')]:
        scores = rows['errors',10,step,'ice','FC']
        for j,t in enumerate(('early','late')):
            row, = [x for x in lines if x[:3]==['errors',method,t]]
            require(len(row)==len(header),'archive width')
            for offset,col in [(0,'ice'),(2,'ice_order')]:
                v = D(row[header.index(col)])
                require(v.is_finite() and abs(v-scores[j+offset])<=TIE,
                        f'archive {method} {t} {col}')


def verify(text,archive,pairs=164,checked=20):
    lines = iter(text.splitlines())
    rows = {}
    def take(key,k,integers=False):
        line = next(lines,'').split()
        prefix = list(map(str,key))
        require(len(line)==len(key)+k and line[:len(key)]==prefix,'row '+str(key))
        tail = line[len(key):]
        if integers:
            require(all(x.isascii() and x.isdigit() for x in tail),'counts')
            vals = tuple(map(int,tail))
        else:
            vals = tuple(map(D,tail))
            require(all(x.is_finite() for x in vals),'finite')
        rows[key] = vals
        return vals

    require(take(('pairs',),1,True)==(pairs,),'pair count')
    for fine,coarse in STEPS:
        setting = (fine,coarse)
        if fine==2:
            require(take(('scalar',*setting),2,True)==(checked,8*checked),'scalar coverage')
        require(sum(take(('gates',*setting),3,True))==pairs,'gate totals')
        for field in ['ice','rime']:
            endpoint,contrast = take(('boundary',*setting,field),2)
            require(0<=contrast<=2*endpoint+EPS and endpoint>=0,'boundary')
        for field in CHANNELS:
            k = (*setting,field)
            for path in ['FF','CF','FC','CC']:
                a,b,c,d,drift = take(('errors',*k,path),5)
                require(min(a,b,c,d,drift)>=0,'negative error')
                require(c<=2*a+EPS and d<=2*b+EPS,'endpoint triangle')
                require(abs(c-d)<=drift+EPS,'drift triangle')
            for j,t in enumerate(['early','late']):
                cf,fc,ties = take(('counts',*k,t),3,True)
                require(cf+fc+ties==pairs,'pair totals')
                x,y,z,xy,xz,yz = take(('terms',*k,t),6)
                require(min(x,y,z)>=0,'negative square')
                for a,b,cross in ((x,y,xy),(x,z,xz),(y,z,yz)):
                    require(abs(cross)<=2*(a*b).sqrt()+EPS,'cross term')
                for path,sq in [('CF',x),('FC',y),('CC',x+y+z+xy+xz+yz)]:
                    mean = rows['errors',*k,path][j+2]
                    require(mean**2<=sq+EPS,'mean square')
            if field=='ice':
                def loss(path):
                    early,late = rows['errors',*k,path][2:4]
                    return (early+late)/2
                savings = take(('repair',*setting),2)
                for actual,path in zip(savings,('FC','CF'),strict=True):
                    require(abs(actual-(loss('CC')-loss(path)))<=EPS,'signed savings')
    # Strict preference in all three hourly settings, excluding the aligned control.
    hourly = [rows['repair',f,3600] for f in (10,2,0)]
    winner = 'neither'
    for j,name in enumerate(('prefix','suffix')):
        if all(v[j]>TIE and v[j]>v[1-j]+TIE for v in hourly):
            winner = name
    require(next(lines,'')=='decision '+winner,'decision')
    require(next(lines,None) is None,'trailing rows')
    check_archive(rows,archive)
    return rows,winner
