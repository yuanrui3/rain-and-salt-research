"""Independent high-precision ledger for the warm, fixed-area reduction."""
from decimal import Decimal as D, localcontext


def ledger(excess,ground,depths):
    with localcontext() as ctx:
        ctx.prec=55
        x,g=map(lambda v:D(str(v)),(excess,ground))
        base=D('75.6')
        soil=x+base
        outflow=runoff=rain=D(0)
        stock=soil+g
        recharge_fraction=1-(-D(1)/48).exp()
        release_fraction=1-(-D(1)/840).exp()
        rows=[]
        rate_hits=capacity_hits=0
        for amount in depths:
            p=D(str(amount))
            rain+=p
            limiting_rate=max(D(0),p-10)
            eligible=p-limiting_rate
            accepted=min(eligible,135-soil)
            rate_hits+=int(limiting_rate>0)
            capacity_hits+=int(eligible>accepted)
            assert 0<=accepted<=min(10,p)
            runoff+=p-accepted
            soil+=accepted
            assert base<=soil<=135
            flux=(soil-base)*recharge_fraction
            soil-=flux
            g+=flux
            drain=g*release_fraction
            g-=drain
            outflow+=drain
            assert 0<=soil-base<=D('59.4')*(1-recharge_fraction)+D('1e-49')
            assert min(flux,drain,g,runoff,outflow)>=0
            assert abs((soil+g+runoff+outflow)-(stock+rain))<D('1e-48')
            rows.append((soil-base,g,runoff,outflow))
        gap=min(abs(rows[-1][0]-50),abs(rows[-1][2]-5))
        ok=rows[-1][0]>=50 and rows[-1][2]<=5
        return rows,ok,gap,rate_hits,capacity_hits
