"""One adversarial history under four state representations."""
import quiet_storage as s

PREFIX = '0000000010100110010011001'
PERIOD = '111000100100101'
N = 17520


def replay():
    lo,hi,den = 0,1,1
    fixed = (0,4096)
    offset = (0.,1.)
    code = (108.,109.)
    for n in range(N):
        yield (2*lo<den<=2*hi,fixed,offset,code)
        g = int(PREFIX[n] if n<len(PREFIX) else PERIOD[(n-len(PREFIX))%len(PERIOD)])
        lo,hi,den = 3*lo+g*den,3*hi+g*den,4*den
        fixed = tuple(s.advance(i,g*4096) for i in fixed)
        offset = tuple(v+(g-v)/4 for v in offset)
        code = tuple(v+(108+g-v)/4 for v in code)


def report():
    stamps = [[],[],[],[]]
    for n,(hit,f,x,y) in enumerate(replay()):
        for log,value in zip(stamps,(hit,f[0]<2048<=f[1],x[0]<.5<=x[1],y[0]<108.5<=y[1])):
            if value:
                log.append(n)
    for name,seq in zip(('exact','fixed','offset','code'),stamps):
        print(name,len(seq),seq[-1],min(set(seq)^set(stamps[0]),default='none'))


if __name__=='__main__':
    report()
