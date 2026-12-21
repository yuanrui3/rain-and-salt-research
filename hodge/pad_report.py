"""Summarize intervention effects by counting layouts and changes separately."""
from pad_table import parse,tables,KEYS,ORIGINS


def report(lines):
    scores,changes = parse(lines)
    def wins(o,i):
        return all(scores[o,k][i][2]<-1e-12 for k in KEYS)
    previous,current = [{o for o in ORIGINS if wins(o,i)} for i in (0,1)]
    altered = len(previous^current)
    span = [scores[o,(5,'plane')][1][2] for o in ORIGINS]
    persists = min(span)<-1e-12 and max(span)>1e-12
    fixed = all(not changes[o,m][0] for o in ORIGINS if set(o)<={0,3}
                for m in ('Linear','Chart'))
    assert fixed
    intro = f"""# Can edge copies change the lighting comparison?

**{altered} of 16 placements changed their four-win decision.** The original encoder gave Linear four wins at {len(previous)} placements. Ignoring repeated samples in the palette objective gave it four wins at {len(current)}. The counts of passes lost and gained were {len(previous-current)} and {len(current-previous)}, respectively.

The [intervention](PadPlan.md) keeps all 672 bytes of capacity, both mappings and the physical sites fixed. It changes how scalar palettes are chosen on partial blocks. Across all four corner placements both representations kept identical bytes, as predicted by equal multiplicities. The earlier decision at the original corner stands.

## Paired comparisons

Each cell counts placements. Read the arrow from counting copies to ignoring copies. Linear wins when its error in the signed stamp response is lower than Chart's by more than 1e−12. RMS differences below are Linear minus Chart.

At 5 mm under in-plane lights, the new differences ranged from {min(span):.9g} to {max(span):.9g}. """
    if persists:
        intro += "Both signs survived the intervention, so repeated weighting alone cannot explain the reversal."
    else:
        intro += "The new comparison did not include both a strict win and a strict loss."
    text = list(tables(lines))
    split = text.index('')
    middle = """## Where the decoded textures changed

Each triple counts changed scalar blocks out of 80, sites with any changed channel out of 221 and changed interior sites out of 165. A pass requires four wins at one placement. The last two columns refer to whether copies count in the objective. The allocated border remains filled in both versions."""
    end = """The [archive](pad.txt) gives both RMS errors and their difference before and after the change. A second reader checked decoded samples and a separate quadrature checked the footprint. All original errors matched the [original archive](block.txt) within 1e−12. These are dependent placements of one synthetic surface at eight seconds. They give no estimate of how often a viewer notices a difference.

Run `python -B hodge/pad_score.py` to reproduce the archive and `python -B hodge/test_pad_report.py` to verify the report."""
    return '\n\n'.join([intro,'\n'.join(text[:split]),middle,'\n'.join(text[split+1:]),end])+'\n'


if __name__=='__main__':
    from pathlib import Path
    print(report(Path(__file__).with_name('pad.txt').read_text().splitlines()),end='')
