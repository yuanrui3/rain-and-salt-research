"""Check every smaller face by an inverse test and verify a four-light mix."""
from fractions import Fraction as F
from itertools import combinations
from test_patch_drift import inputs,response,scalar,load_model,np,Path
from patch_support import stationary,matrix,read,gram

S = 10**21
D = 10**9
IDS = [0,1,6,29]


def det(a):
    if len(a)==1:
        return a[0][0]
    if len(a)==2:
        return a[0][0]*a[1][1]-a[1][0]*a[0][1]
    assert len(a)==3
    (a,b,c),(d,e,f),(g,h,i) = a
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)


def possible(a):
    den = det(a)
    if den==0:
        return False
    for j in range(len(a)):
        b = [row[:j]+[-1]+row[j+1:] for row in a]
        if den*det(b)<=0:
            return False
    return True


def certify(m):
    assert len(m)==33 and m==[list(row) for row in zip(*m)]
    seen = 0
    for n in (1,2,3):
        for ids in combinations(range(33),n):
            a = [[2*(m[i][j]+D)-1 for j in ids] for i in ids]
            assert not possible(a)
            seen += 1
    assert seen==6017
    tag,w = stationary(m,IDS)
    assert tag=='witness' and min(w)>0 and sum(w)==1
    values = [sum(m[i][j]*v for j,v in zip(IDS,w)) for i in IDS]
    assert len(set(values))==1 and values[0]+F(1,2)< -D
    return w,values[0]/S


def check():
    assert possible([[1,-2],[-2,1]]) and possible([[-1]])
    assert not possible([[1,-1],[-1,1]]) and not possible([[1,0],[0,2]])
    assert stationary([[0,0],[0,0]],[0,1])[0]=='curvature'
    assert stationary([[1,1],[1,2]],[0,1])[0]=='boundary'
    assert stationary([[-D]],[0])[0]=='unresolved'
    assert stationary([[-D-1]],[0])[0]=='witness'
    rows = Path(__file__).with_name('patch-support.txt').read_text().splitlines()
    assert all(r.startswith('row ') for r in rows[:33])
    archived = [list(map(int,r.split()[1:])) for r in rows[:33]]
    w,score = certify(archived)
    assert rows[-3].split()[-5:]==['witness','0','1','6','29']
    assert abs(score-F(rows[-1].split()[1]))<F(1,10**23)
    assert all(abs(u-F(v))<F(1,10**13) for u,v in zip(w,rows[-2].split()[1:],strict=True))
    pred,_ = read()
    q = gram(pred['both'])-gram(pred['main'])
    local = matrix(q)
    for i,j in np.ndindex(33,33):
        x = (F(float(q[i,j]))+F(float(q[j,i])))/2
        assert abs(x-F(local[i][j],S))<=F(1,2*S)
    certify(local)
    g,_,codes = inputs()
    mask = np.tile(g.reshape(-1,2),2).ravel()
    u = scalar(load_model(),'neural',100)
    values = []
    for name in ('both','main'):
        y = response(u,codes[name],mask,'float')
        z = sum(y[...,i]*float(t) for i,t in zip(IDS,w))
        a,b,c,d = z.transpose(1,0,2)
        values.append(np.mean(((a-b)-(c-d))**2))
    delta = values[0]-values[1]
    assert delta< -1e-12 and abs(delta-float(score))<1e-18


if __name__=='__main__':
    check()
