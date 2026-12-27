"""Invented exceptions at block boundaries, malformed streams and padding."""
from frost_reuse import BASE,N,CO,check,layout,unpack,bits


def rejects(blob,a,reason):
    try:
        unpack(blob,a)
    except ValueError as e:
        assert str(e)==reason
    else:
        raise AssertionError(reason)


def main():
    for a in (2,4):
        _,index,end = layout(a)
        for count in range(9):
            raw = bytearray(BASE)
            for i in range(N):
                row = [0,8191]*4
                if i>=N-count:
                    row[7] = i
                raw.extend(bytes([1,2]*3+[1,i])+bits(row,13))
            b = check(bytes(raw),a)
            assert len(b)==end+N-1+(13*count+7)//8
            rejects(b[:-1],a,'length')
            rejects(b+b'0',a,'length')
            for p in (CO,index):
                rejects(b[:p]+bytes([b[p]^1])+b[p+1:],a,'offset')
            if 0<count<8:
                p = end+N-1
                rejects(b[:p]+bytes([b[p]|1])+b[p+1:],a,'padding')
        for mode in ('equal','distinct','mixed'):
            raw = bytearray(BASE)
            for i in range(N):
                codes = [0]*8 if mode=='equal' else list(range(8))
                if mode=='mixed':
                    codes = [0,1]+[k+2 if i&(1<<k) else k%2 for k in range(6)]
                raw.extend(bytes(codes)+bits(codes,13))
            check(bytes(raw),a)
    print('PASS both layouts, all tail lengths, malformed offsets, padding and truncation')


if __name__=='__main__':
    main()
