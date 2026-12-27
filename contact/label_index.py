"""A linear suffix directory for the final-label response."""
from bisect import bisect_left,bisect_right
from marked_sequence_codec import coefficients,before,encode,decode,query


class Directory:
    def __init__(self,z,k):
        self.n = n = len(z)-1
        self.k = k
        self.coef = coefficients(n,k)[-1]
        self.z = tuple(z)
        self.ids = {x:i for i,x in enumerate(dict.fromkeys(z))}
        self.text = s = tuple(self.ids[x] for x in z)
        self.first = [s.index(i) for i in range(len(self.ids))]
        self.edges = [i for i in range(n) if s[i]!=s[i+1]]
        self.prefix = [0]
        for i in self.edges:
            self.prefix.append(self.prefix[-1]+i)
        self.suffixes = sorted(self.edges,key=lambda i:s[i:])
        self.low = []
        self.offsets = [len(self.ids)]
        last = ()
        for i in self.suffixes:
            suffix = s[i:]
            lcp = 0
            for a,b in zip(last,suffix):
                if a!=b:
                    break
                lcp += 1
            lo = bisect_left(self.edges,i+max(0,lcp-1))
            self.low.append(lo)
            self.offsets.append(self.offsets[-1]+self.span(i,lo,len(self.edges)))
            last = suffix
        self.size = self.offsets[-1]

    def span(self,i,lo,hi):
        a,b = self.coef
        return (hi-lo)*(a*(self.n+i)+b)-a*(self.prefix[hi]-self.prefix[lo])

    def rank(self,chunks):
        if len(chunks)!=self.k+1:
            raise ValueError('wrong marker count')
        n = self.n
        a,w,c = chunks[-1]
        if not (0<=w<=n and 0<=a<=n-w and 0<=c<=n-w):
            raise ValueError('bad ramp')
        start = bisect_left(self.edges,c)
        end = bisect_left(self.edges,c+w)
        if start==end:
            return self.text[c]
        i,j = self.edges[start],self.edges[end-1]
        length = j-i+1
        word = self.text[i:j+2]
        row = bisect_left(self.suffixes,word,key=lambda h:self.text[h:h+len(word)])
        origin = self.suffixes[row]
        stop = bisect_left(self.edges,origin+length-1)
        assert self.edges[stop]==origin+length-1 and stop>=self.low[row]
        reduced = [*chunks[:-1],(a+i-c,length,0)]
        t = n-length+1
        local = encode(n,reduced)-before(t,1,self.coef)
        return self.offsets[row]+self.span(origin,self.low[row],stop)+local

    def unpack(self,rank):
        if type(rank)!=int or not 0<=rank<self.size:
            raise ValueError('invalid rank')
        if rank<len(self.first):
            return [(0,0,0)]*self.k+[(0,0,self.first[rank])]
        row = bisect_right(self.offsets,rank)-1
        i = self.suffixes[row]
        local = rank-self.offsets[row]
        first = lo = self.low[row]
        hi = len(self.edges)
        while hi-lo>1:
            mid = (hi+lo)//2
            if self.span(i,first,mid)<=local:
                lo = mid
            else:
                hi = mid
        t = self.n+i-self.edges[lo]
        index = local-self.span(i,first,lo)
        chunks = decode(self.n,self.k,before(t,1,self.coef)+index)
        a,w,c = chunks[-1]
        assert c==0 and w==self.n+1-t
        chunks[-1] = a,w,i
        return chunks

    def read(self,rank,x,doses):
        return self.z[query(self.unpack(rank),x,doses)]
