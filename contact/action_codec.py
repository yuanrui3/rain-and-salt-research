"""Rank and unrank finite-horizon response classes for a fixed integer table."""
from bisect import bisect_right
from action_probe import depths
from action_count import symbols
from horizon import refine
from shaded_window import differences
from recovery_window import Transfer


class Codec:
    def __init__(self,table,h):
        if type(h) is not int or h<0 or len(table)<2:
            raise ValueError('Expected nonnegative horizon and at least two states')
        self.table = tuple(table)
        self.n = n = len(table)-1
        self.h = h
        edges = differences(self.table)
        for depth,states in enumerate(depths(self.table)):
            if depth==h or len(set(states))==n+1:
                break
            edges = refine(edges)
        self.states = states
        self.reps = tuple(states.index(k) for k in range(len(set(states))))
        self.seq = seq = symbols(edges,states)
        # Longest prefix already seen at any earlier start. Overlaps allowed.
        row = [0]*(n+1)
        self.prior = [0]*n
        for i in reversed(range(n)):
            for j in range(i):
                row[j] = row[j+1]+1 if seq[i]==seq[j] else 0
                self.prior[i] = max(self.prior[i],row[j])
        self.offset = [len(self.reps)]
        for i in range(n):
            self.offset.append(self.offset[-1]+sum(n-k+1 for k in self.lengths(i)))
        self.size = self.offset[-1]

    def lengths(self,i):
        if self.seq[i]:
            for k in range(self.prior[i]+1,self.n-i+1):
                if self.seq[i+k-1]:
                    yield k

    def encode(self,f):
        if f.cap!=self.n:
            raise ValueError('Wrong cap')
        a,b = f.low,f.low+f.width
        while a<b and not self.seq[a]:
            a += 1
        if a==b:
            return self.states[f.low]
        while not self.seq[b-1]:
            b -= 1
        k = b-a
        block = self.seq[a:b]
        i = next(j for j in range(a+1) if self.seq[j:j+k]==block)
        rank = self.offset[i]+f.start+(a-f.low)
        for length in self.lengths(i):
            if length==k:
                return rank
            rank += self.n-length+1
        raise AssertionError('Missing block')

    def decode(self,rank):
        if type(rank) is not int or not 0<=rank<self.size:
            raise ValueError('Invalid label')
        if rank<len(self.reps):
            return Transfer(self.n,0,self.reps[rank],0)
        i = bisect_right(self.offset,rank)-1
        r = rank-self.offset[i]
        for k in self.lengths(i):
            if r<=self.n-k:
                return Transfer(self.n,r,i,k)
            r -= self.n-k+1
        raise AssertionError('Missing placement')

    def query(self,rank,x,y,steps,action):
        if type(action) is not bool or len(steps)>self.h:
            raise ValueError('Query outside contract')
        f = self.decode(rank)
        a,b = f(x),f(y)
        for d in steps:
            if type(d) is not int or d not in (-1,1):
                raise ValueError('Expected unit steps')
            a,b = max(0,min(self.n,a+d)),max(0,min(self.n,b+d))
        return self.table[min(self.n,b+action)]-self.table[a]
