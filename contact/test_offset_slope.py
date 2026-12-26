from offset_slope import encode_pair,decode_pair,limit,bound

for bits in (8,11,12):
    m = limit(bits)
    assert decode_pair(encode_pair((0,0,1),bits),bits)==(0,0,1)
    assert encode_pair((1,-1,8*m),bits)==((m+1)<<bits)+m-1
    for k in range(-m,m+1):
        word = ((k+m)<<bits)+(m-k)
        assert encode_pair((k,-k,4*m),bits)==word
        assert encode_pair(decode_pair(word,bits),bits)==word
    for word in (-1,1<<(2*bits),2*m+1,(2*m+1)<<bits):
        try:
            decode_pair(word,bits)
        except ValueError:
            continue
        raise AssertionError('Bad word accepted')
    for row in [(0,0,0),(0,0,-1),(.251,0,1),(0,-.251,1)]:
        try:
            encode_pair(row,bits)
        except ValueError:
            continue
        raise AssertionError('Invalid slopes accepted')
assert bound(11)<.000692 and bound(8)>.001
print('Pole, ties, signed diagonal, limits and reserved words passed.')
