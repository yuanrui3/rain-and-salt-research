"""Reachable decisions for every retained subset by independent bias enumeration."""
from functools import lru_cache
from itertools import product,combinations
from pathlib import Path
from test_contact_read import rebuild
from loss_certificate import minimal

ROOT = Path(__file__).resolve().parent
TIMES = range(2,13)
FULL = (1<<2048)-1
KEPT = {t:sum(1<<s for s in range(2048) if s&(1<<(t-2))) for t in TIMES}


@lru_cache(None)
def possibilities(z,g,r):
    # One bit per retained subset. Propagate possible last resolved times.
    dp = {None:FULL}
    for times in ([TIMES] if g=='channel' else [range(2,6),range(6,13)]):
        merged = {}
        for d in range(-2*(10-r),2*(10-r)+1):
            if times.start==2 and abs(d)>2*r:
                continue
            current = dp.copy()
            for t in times:
                x = z[t]-d
                missing = FULL^KEPT[t]
                quiet = FULL if x-2*r<=10 and x+2*r>=-10 else missing
                loud = FULL if abs(x)+2*r>10 else missing
                resolved = 0
                for last,v in current.items():
                    resolved |= v&loud
                    current[last] = v&quiet
                current[t] = resolved
            for last,v in current.items():
                merged[last] = merged.get(last,0)|v
        dp = merged
    answers = {}
    for last,mask in dp.items():
        label = 'never' if last is None else 'censored' if last>=10 else str(last)
        answers[label] = answers.get(label,0)|mask
    return answers


def check_cases(rows):
    _,data = rebuild()
    assert len(rows)==242
    for row in rows:
        name,g,k,label,size,count,first = row.split()
        z = tuple(v[0]-v[1] for v in data[name])
        states = possibilities(z,g,int(k))
        full = [a for a,m in states.items() if m>>2047]
        assert full and (full[0] if len(full)==1 else 'ambiguous')==label
        _,predicted = minimal(z,g,int(k))
        found = []
        for mask in range(2048):
            candidates = {a for a,m in states.items() if (m>>mask)&1}
            assert candidates and set(full)<=candidates
            subset = tuple(t for t in TIMES if mask>>(t-2)&1)
            if len(candidates)==1:
                found.append(subset)
            assert (len(candidates)==1)==any(set(s)<=set(subset) for s in predicted)
        if not found:
            assert (size,count,first)==('-','0','-')
        else:
            n = min(map(len,found))
            best = sorted(s for s in found if len(s)==n)
            assert predicted==tuple(best)
            assert (size,count,first)==(str(n),str(len(best)),','.join(map(str,best[0])))


def check_tails(rows):
    for row,(g,r) in zip(rows,product(('channel','reset'),range(11)),strict=True):
        tot = [0]*4
        for y in product((-14,-11,-10,0,10,11,14),repeat=3):
            z = [0]*10+list(y)
            label,sets = minimal(z,g,r)
            bias = range(-2*(10-r),2*(10-r)+1)
            allowed = {d for d in bias if g=='reset' or abs(d)<=2*r}
            fits = [{d for d in allowed if abs(v-d)<=10+2*r} for v in y]
            winners = []
            for n in range(4):
                for c in combinations((10,11,12),n):
                    if not allowed.intersection(*(fits[t-10] for t in c)):
                        winners.append(c)
            assert bool(winners)==(label=='censored')
            if winners:
                best = len(winners[0])
                assert sets==tuple(s for s in winners if len(s)==best)
                tot[best]+=1
        assert tot[3]==0 and row.split()==[g,str(r),'343',str(tot[1]),str(tot[2])]


if __name__=='__main__':
    text = (ROOT/'loss-certificate.txt').read_text().splitlines()
    check_cases(text[1:243])
    check_tails(text[244:])
    z = (0,)*10+(10,-10,10)
    assert minimal(z,'channel',0)[0]=='never'
    assert possibilities(z,'channel',0)['censored']>>1023&1
    assert minimal(z[:-1]+(11,),'channel',0)==('censored',((12,),))
