"""Check applied commands separately from requested schedules and contact."""
from contact_join import ACTIONS,UPDATES,join,keys
from quartet import clock
from validate import require


def check_spans(stops,actions,spans):
    require(type(spans) is list and spans,'missing spans')
    require(stops and all(clock(t)>clock(s) for s,t in zip([0]+stops,stops)),'stops')
    start = index = 0
    actual = []
    pressed = False
    for row in spans:
        require(type(row) is dict and set(row)=={'call','start','stop','tokens','pressed'},'fields')
        require(index<len(stops) and clock(row['call'])==index,'update')
        end = clock(row['stop'])
        require(clock(row['start'])==start and start<end<=stops[index],'clock coverage')
        require(type(row['tokens']) is list,'tokens')
        for token in row['tokens']:
            require(token==('lift' if pressed else 'press'),'command order')
            actual.append((start,token))
            pressed = not pressed
        require(type(row['pressed']) is bool and row['pressed']==pressed,'latch')
        start = end
        index += int(end==stops[index])
    require(index==len(stops) and actual==actions,'execution history')


def execution(streams):
    require(type(streams) is list and len(streams)==8,'run count')
    expected = {v:k for k,v in keys().items()}
    for stream in streams:
        require(type(stream) is dict and set(stream)=={'run','spans'},'stream fields')
        name = stream['run']
        require(type(name) is str and name in expected,'run identity')
        s,h,_ = expected.pop(name)
        check_spans(UPDATES[s],ACTIONS[h],stream['spans'])
    require(not expected,'missing run')


def combined(plan,views,physical,applied):
    result = join(plan,views,physical)
    execution(applied)
    return result
