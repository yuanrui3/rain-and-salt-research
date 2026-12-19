"""Eligibility and paired diagnostics for the single-site contact fixture."""
import math

COMMANDS = ('hit','miss')
POLICIES = ('ample','limited')
KEYS = {(c,p) for c in COMMANDS for p in POLICIES}
IDENTITY = ('build','object','event','site','surface','unit','forcing','other_actions')
FIELDS = {'time','level','contact','pressure','gap','trace','occupancy','reason','identity'}


def require(condition,why):
    if not condition:
        raise ValueError(why)


def loss(response):
    """Ample response in micrometres. The final run must persist to the end."""
    last = None
    quiet = 0
    for time,value in enumerate(response):
        if abs(value)>10:
            last,quiet = time,0
        else:
            quiet += 1
    if last is None:
        return ('never',)
    if quiet<3:
        return ('censored',len(response)-1)
    return ('bracket',last,last+1,quiet-1)


def validate_row(row,time,command,policy):
    require(type(row) is dict and set(row)==FIELDS,'fields')
    for field in ('time','level','gap','occupancy'):
        require(type(row[field]) is int,'integer field')
    require(row['time']==time,'clock')
    require(type(row['contact']) is bool and type(row['trace']) is bool,'flag')
    p = row['pressure']
    require(type(p) in (int,float) and (type(p) is int or math.isfinite(p)),'pressure')
    active = command=='hit' and time in (2,3)
    require(row['contact']==active,'collision')
    if active:
        require(p>1 and abs(row['gap'])<=10,'hit evidence')
    else:
        require(p==0 and row['gap']>100,'clearance evidence')
    identity = row['identity']
    require(type(identity) is dict and set(identity)==set(IDENTITY),'identity fields')
    require(all(type(x) is str and x.strip() for x in identity.values()),'empty identity')
    require(identity['unit']=='um','unit')
    keep = command=='hit' and time>=2 and (policy=='ample' or time<6)
    require(row['trace']==keep,'retention')
    require(row['occupancy']==int(keep)+int(time>=6),'occupancy')
    evicts = command=='hit' and policy=='limited' and time==6
    require(row['reason']==('capacity' if evicts else 'none'),'eviction reason')


def assess(histories):
    """Accept four dictionary records in any order. Never fill gaps in a trace."""
    require(type(histories) is list and len(histories)==4,'branch count')
    data = {}
    common = None
    end = None
    for branch in histories:
        require(type(branch) is dict and set(branch)=={'command','policy','capacity','rows'},'branch fields')
        c,p = branch['command'],branch['policy']
        require(c in COMMANDS and p in POLICIES and (c,p) not in data,'branch identity')
        capacity = branch['capacity']
        require(type(capacity) is int and capacity==(2 if p=='ample' else 1),'capacity')
        rows = branch['rows']
        require(type(rows) is list and 5<=len(rows)<=13,'window')
        if end is None:
            end = len(rows)-1
        require(end==len(rows)-1,'unmatched window')
        for t,row in enumerate(rows):
            validate_row(row,t,c,p)
            if common is None:
                common = row['identity']
            require(row['identity']==common,'unmatched identity')
        data[c,p] = rows
    require(set(data)==KEYS,'branch identity')
    require(len({rows[0]['level'] for rows in data.values()})==1,'initial field')
    for c in COMMANDS:
        for t in range(end+1):
            a,b = (data[c,p][t] for p in POLICIES)
            require(all(a[key]==b[key] for key in ('contact','pressure','gap')),'witness mismatch')
            require(t>=6 or a['level']==b['level'],'pre-eviction difference')
    def level(c,p,t):
        return data[c,p][t]['level']
    contrasts = {p:[level('hit',p,t)-level('miss',p,t) for t in range(end+1)] for p in POLICIES}
    require(all(seq[:2]==[0,0] for seq in contrasts.values()),'baseline')
    results = []
    for t in range(6,end+1):
        a,b = (contrasts[p][t] for p in POLICIES)
        hit,miss = (level(c,'limited',t)-level(c,'ample',t) for c in COMMANDS)
        require(hit-miss==b-a,'contrast mismatch')
        resolved = abs(a)>10,abs(b)>10
        category = 'same-status'
        if resolved==(True,False):
            category = 'lost'
        elif resolved==(False,True):
            category = 'stale'
        elif all(resolved) and a*b<0:
            category = 'reversed'
        results.append((t,hit,miss,b-a,category,abs(abs(a)-abs(b))>10))
    return dict(release=(3,4),end=end,storage='observed' if end>=6 else 'incomplete',
                effect=loss(contrasts['ample']),errors=results)
