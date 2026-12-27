"""Invented execution records for the existing contact join."""
from contact_join import keys,UPDATES


def spans(stops,pair=None,dense=False):
    commands = {} if pair is None else {pair[0]:'press',pair[1]:'lift'}
    cuts = sorted({0,*stops,*commands,*(range(stops[-1]) if dense else [])})
    return [dict(call=sum(t<=i for t in stops),start=i,stop=j,
                 tokens=[commands[i]] if i in commands else [],
                 pressed=bool(pair and pair[0]<=i<pair[1]))
            for i,j in zip(cuts,cuts[1:])]


def fixture(dense=False):
    return [dict(run=name,spans=spans(UPDATES[s],None if h else (2,4),dense))
            for (s,h,c),name in keys().items()]
