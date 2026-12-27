"""Run the material comparison with the original checked patch constructors."""
from pathlib import Path
import sys
from score import compare


def run():
    here = Path(__file__).resolve().parents[1]/'penalties'
    sys.path.insert(0,str(here))
    import codes
    import table
    model = codes.load_model()
    return compare(codes.patch('reference',model),codes.patch('neural',model),
                   table.lookup_patch(),{'neural':(here/'codes.txt').read_text(),
                                         'lookup':(here/'table.txt').read_text()})


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(run(),end='')
