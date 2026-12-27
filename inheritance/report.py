"""Build the human-readable tables from a validated summary."""
from pathlib import Path
from decimal import Decimal as D
from verify_summary import verify

HERE = Path(__file__).resolve().parent


def fmt(x):
    return '0' if not x else f'{x:.7e}'


def table(lines,names,body):
    lines.append('| '+' | '.join(names)+' |')
    lines.append('|---'+'|---:'*(len(names)-1)+'|')
    for cells in body:
        if len(cells)!=len(names):
            raise ValueError('table width')
        lines.append('| '+' | '.join(fmt(v) if isinstance(v,D) else str(v) for v in cells)+' |')
    lines.append('')


def render(text,archive,pairs=164,checked=20):
    rows,winner = verify(text,archive,pairs,checked)
    settings = [('10 s / 1 h',10,3600),('2 s / 1 h',2,3600),
                ('Continuous / 1 h',0,3600),('10 s / 60 s',10,60)]
    conclusion = {
        'prefix':'Repairing the earlier weather calculation saved more thickness contrast error.',
        'suffix':'Repairing the skipped interval saved more thickness contrast error.',
        'neither':'Neither repair met the strict rule across all three references.'}
    lines = ['# Where did the thickness contrast error enter?', '',
             '**'+conclusion[winner]+'** The [decision](Plan.md) requires positive savings '
             'and a strict advantage with each fine reference at the hourly coarse setting. '
             'The 60-second control is separate.', '',
             f'The same {pairs} previously inspected synthetic storm pairs enter every comparison. '
             'Both histories start from the same initial state and swap two weather events. '
             'The prefix ends immediately before the common weather interval. '
             'The suffix is that interval. F means fine and C means coarse. '
             'FC repairs only the prefix of CC. CF repairs only the suffix.', '',
             '## Mean absolute error in wet-first minus dry-first thickness', '',
             'All values below are in mm, averaged over the early and late schedules. '
             'Savings subtract the repaired error from CC, so a negative value means the repair hurt. '
             'Step labels give fine and coarse settings. The reference always uses an unsplit fine suffix.', '']
    def main(label,f,c):
        losses = []
        for path in ('FF','CF','FC','CC'):
            _,_,a,b,_ = rows['errors',f,c,'ice',path]
            losses.append((a+b)/2)
        return [label,*losses,*rows['repair',f,c]]
    table(lines,['Steps','FF','CF','FC','CC','Prefix savings','Suffix savings'],
          [main(*s) for s in settings])
    lines += ['The same comparison by schedule follows. Pair counts state how often each repair '
              'had lower contrast error. Ties use the fixed absolute tolerance of 10⁻⁹.', '']
    body = []
    for label,f,c in settings:
        for j,t in enumerate(('early','late')):
            losses = [rows['errors',f,c,'ice',path][2+j] for path in ('CC','FC','CF')]
            cf,fc,ties = rows['counts',f,c,'ice',t]
            body.append([label+' '+t,*losses,fc,cf,ties])
    table(lines,['Steps and timing','CC','FC','CF','Prefix better','Suffix better','Ties'],body)
    lines += ['## What arrived at the boundary?', '',
              'The first four numbers compare the coarse and fine states immediately before the skip. '
              'Thickness is in mm. The last three count pairs by the number of positive final reference gates.', '']
    table(lines,['Steps','Thickness branch','Thickness contrast','Rime branch','Rime contrast',
                 'Zero','One','Two'],
          [[label,*rows['boundary',f,c,'ice'],*rows['boundary',f,c,'rime'],*rows['gates',f,c]]
           for label,f,c in settings])
    lines += ['## Propagation through a fixed material', '',
              'The following diagnostics use the ten-second reference and hourly coarse updates. '
              'Errors average both schedules. Drift is the RMS change in the contrast when the update moves. '
              'Thickness uses mm. Packed frost is divided by 255. Normal errors are Euclidean distances '
              'between vectors. All 16 sites count, including closed ones.', '']
    body = []
    for field in ('ice','rime','continuous','packed','rough','normal'):
        cells = []
        for path in ('CC','FC','CF'):
            _,_,a,b,d = rows['errors',10,3600,field,path]
            cells.append(((a+b)/2,d))
        body.append([field,*[p[0] for p in cells],*[p[1] for p in cells]])
    table(lines,['Output','CC error','FC error','CF error','CC drift','FC drift','CF drift'],body)
    lines += ['All paths and the target share a neural decoder and the target coverage of each history. '
              'This isolates the effect of the numerical state supplied to that decoder. '
              'The earlier analytic shading target is different.', '',
              '## Cancellation in the thickness contrast', '',
              'For the same primary setting, P is the signed error of CF and S the signed error of FC. '
              'I is the remaining signed error of CC after subtracting both. Entries are means in mm². '
              'The first six sum to the mean squared error of CC. Negative terms indicate cancellation. '
              'The decision uses absolute errors instead.', '']
    terms = [(t,rows['terms',10,3600,'ice',t]) for t in ('early','late')]
    table(lines,['Timing','P²','S²','I²','2PS','2PI','2SI','CC squared error'],
          [[t,*vals,sum(vals)] for t,vals in terms])
    lines += ['[All rows](results.txt) include branch and contrast errors, counts, drift and '
              'signed terms for each setting. [Checks](verify_summary.py) compare the original '
              'FC thickness means with the [timing archive](../penalties/weather.txt). '
              'The prefix and suffix have unequal durations. This experiment measures neither '
              'the cost of a repair nor its visibility to players. It cannot establish behavior '
              'on new storms, real ice or player contact.']
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    print(render((HERE/'results.txt').read_text(),
                 (HERE.parent/'penalties/weather.txt').read_text()),end='')
