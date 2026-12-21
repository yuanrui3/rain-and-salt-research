"""Use only the three constructed capture plans and their verified components."""
from audit import DEMO, audit, fixture, scenarios


def draw():
    ink, sub = '#163545','#466170'
    a, b, bridge = '#006f68','#75518a','#c3511a'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="529" '
           'viewBox="0 0 1060 529" role="img" aria-labelledby="title desc">',
           '<title id="title">One capture can link both sides of a proposed evaluation</title>',
           '<desc id="desc">Rows are storms, columns are surfaces and four positions in each '
           'cell represent paths. Only the middle design admits a nonempty joint holdout.</desc>',
           '<rect width="1060" height="529" fill="white"/>']

    def text(x,y,label,size=16,col=ink,weight=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" '
                   f'font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{label}</text>')

    text(28,39,'Which capture plans allow a joint holdout?',26,weight=700)
    text(28,69,'Each dot is a matched example. Read the four paths from left to right within each cell. Empty slots are omitted.',16,sub)
    titles = ('All combinations','Cross within each side','Add one shared example')
    comments = ('Every capture is linked.', 'The two groups share no IDs.', 'Storm 1 meets surface 3 and path 3.')
    labels = ('No split','8 train and 8 test','No split')
    for j,(name,triples,fixed,parents) in enumerate(list(scenarios())[:3]):
        check = audit(fixture(triples,fixed,parents), DEMO)
        assert check.possible_test_counts == ((8,) if j == 1 else ())
        x = 60+343*j
        text(x+130,119,titles[j],19,ink,700,'middle')
        text(x+130,150,'Surface',15,sub,400,'middle')
        for k in range(4):
            text(x+32+64*k,174,k+1,15,sub,400,'middle')
            text(x-11,209+k*44,k+1,15,sub,400,'end')
        for i in range(4):
            for k in range(4):
                cx,cy = x+64*k, 183+i*44
                out.append(f'<rect x="{cx}" y="{cy}" width="62" height="42" fill="#edf2f4"/>')
                for path in range(4):
                    triple = (i,k,path)
                    if triple in triples:
                        colour = a if not j or i < 2 else b
                        if j == 2 and triple == (0,2,2):
                            colour = bridge
                        out.append(f'<circle cx="{cx+10+14*path}" cy="{cy+21}" r="5" fill="{colour}"/>')
        sizes = ' + '.join(map(str,check.components))
        text(x+128,389,f'Linked sizes    {sizes}',16,sub,400,'middle')
        text(x+128,419,labels[j],20,ink,700,'middle')
        text(x+128,449,comments[j],15,ink,400,'middle')
    out.append('<text transform="translate(19,271) rotate(-90)" fill="#466170" '
               'font-size="15" font-family="Arial,sans-serif" text-anchor="middle">Storm</text>')
    out.append('<path d="M30 473 H1030" stroke="#cddade"/>')
    text(28,504,'The orange capture shares a storm with the teal block and both a surface and path with the purple block.',16)
    return '\n'.join(out+['</svg>'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(draw())
