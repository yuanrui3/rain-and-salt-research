"""Invented correction masks, offset checks and malformed records."""
from coverage_reuse import BASE,FIXED,N,OFFSETS,check,expand


def main():
    raw = bytearray(BASE)
    for i in range(N):
        raw.extend([1,2])
        raw.extend(7+k if i&(1<<k) else 1+k%2 for k in range(6))
        raw.extend(bytes([i])*13)
    for width in (8,6):
        blob = check(bytes(raw),width)
        q = FIXED+N*width//8
        def replace(p,x):
            return blob[:p]+bytes([x])+blob[p+1:]
        cases = [(blob[:-1],'exception'),(blob+b'0','tail'),(replace(q,0),'offset'),
                 (replace(q+OFFSETS,1),'exception'),(blob[:q],'layout')]
        if width==8:
            cases.append((replace(FIXED,128),'mask'))
        for bad,reason in cases:
            try:
                expand(bad,width)
            except ValueError as exc:
                assert str(exc)==reason
            else:
                raise AssertionError(reason)
    print('PASS all masks, partial block, lengths, offsets and canonical exceptions')


if __name__=='__main__':
    main()
