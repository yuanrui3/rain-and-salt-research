"""Schedule a single interior reading conditional on the first code."""
from collections import defaultdict
from gap_schedule import triple,best,endpoints,overlap,cases,PRIORS,F,audit


def splice(laws,policy):
    result = {v:m for k,law in enumerate(laws,1) for v,m in law.items() if policy[v[0]]==k}
    assert sum(result.values())==1
    return result


def solve(bank,p):
    cost = defaultdict(lambda:[F(0)]*16)
    mass = defaultdict(F)
    for x,y,aa,bb in bank:
        for k,(a,b) in enumerate(zip(aa,bb,strict=True)):
            for v in a.keys()|b.keys():
                u,w = p*a.get(v,0),(1-p)*b.get(v,0)
                cost[v[0]][k] += min(u,w)/len(bank)
                if k==0:
                    mass[v[0]] += (u+w)/len(bank)
    policy = {v:best(cost[v])[0] for v in sorted(cost)}
    fixed = list(map(sum,zip(*cost.values(),strict=True)))
    risk = sum(min(row) for row in cost.values())
    shuffled = sum(mass[v]*fixed[j-1] for v,j in policy.items())
    assert sum(mass.values())==1 and risk<=min(fixed)<=shuffled
    measured = F(0)
    for x,y,aa,bb in bank:
        a,b = splice(aa,policy),splice(bb,policy)
        for signal,law in [(x,a),(y,b)]:
            marginal = defaultdict(F)
            for (i,_,j),m in law.items():
                marginal[i,j] += m
            assert marginal==endpoints(signal,1,17)
        score = overlap(a,b,p)
        assert audit(x,y)[2][PRIORS.index(p)]<=score
        measured += score/len(bank)
    assert measured==risk
    print(policy,'fixed',min(fixed),'adaptive',risk,'gain',min(fixed)-risk,'shuffled',shuffled)
    return min(fixed),risk


def main():
    bank = []
    for mode in ('neural','reference'):
        for seed,s,t,i,j,q in cases(mode):
            x = q[s].tolist()+[int(q[s,i])]
            y = q[t].tolist()+[int(q[t,j])]
            bank.append((x,y,*[[triple(z,k,False) for k in range(1,17)] for z in (x,y)]))
    for p in PRIORS:
        print('prior',p,'neural 251, reference 142, reference 251, shared')
        fixed,adapt = [sum(col)/3 for col in zip(*(solve([r],p) for r in bank),strict=True)]
        common,conditional = solve(bank,p)
        assert fixed<=common and adapt<=conditional
        print('pair then reading',common-fixed,fixed-adapt)
        print('reading then pair',common-conditional,conditional-adapt)


if __name__=='__main__':
    main()
